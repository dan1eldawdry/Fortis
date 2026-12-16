"""Regression tests for the llama engine's chat() max_tokens handling.

A closure-assignment bug (commit ba0d45f) made max_tokens closure-local in
run(), so every llama-backend chat() call raised UnboundLocalError on the
first read. These tests pin the default resolution and passthrough without
loading a real model and without any async pytest plugin (plain asyncio.run).
"""
import asyncio

import pytest

import engine.llama_engine as llama_engine

THINK_OPEN = "<" + "think" + ">"
THINK_CLOSE = "</" + "think" + ">"


class _FakeLLM:
    def __init__(self, record: list):
        self._record = record

    def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
        self._record.append({"max_tokens": max_tokens, "temperature": temperature, "stream": stream})
        return {"choices": [{"message": {"content": "ok"}}]}


@pytest.fixture
def fake_model(monkeypatch):
    record = []
    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", {"model": _FakeLLM(record), "path": "fake.gguf"})
    return record


def test_default_plain_chat_uses_2048(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}]))
    assert fake_model[0]["max_tokens"] == 2048


def test_default_json_mode_uses_3072(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], json_mode=True))
    assert fake_model[0]["max_tokens"] == 3072


def test_explicit_max_tokens_is_passed_through(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], max_tokens=512))
    assert fake_model[0]["max_tokens"] == 512


def test_explicit_max_tokens_zero_is_respected_not_defaulted(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], max_tokens=0))
    assert fake_model[0]["max_tokens"] == 0


def test_json_mode_content_is_extracted(fake_model):
    payload = "Sure! ```json\n" + '{"ok": true}' + "\n```"

    class _JsonLLM:
        def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
            return {"choices": [{"message": {"content": payload}}]}

    llama_engine._STATE["model"] = _JsonLLM()
    out = asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], json_mode=True))
    assert out == '{"ok": true}'


def test_reasoning_fences_are_stripped(fake_model):
    payload = THINK_OPEN + " pondering hard " + THINK_CLOSE + "\nThe answer is 42."

    class _ReasoningLLM:
        def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
            return {"choices": [{"message": {"content": payload}}]}

    llama_engine._STATE["model"] = _ReasoningLLM()
    out = asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}]))
    assert out == "The answer is 42."


# Updated test cases for _fit_messages behavior

@pytest.fixture
def fake_llm(monkeypatch):
    """Fake LLM that records the messages and max_tokens used."""
    record: list[dict] = []

    class _FakeLLM:
        def __init__(self, record):
            self._record = record

        def n_ctx(self):
            # default, overridden per test
            return 8192

        def tokenize(self, data: bytes):
            # one token per 4 bytes
            return list(data[i:i+4] for i in range(0, len(data), 4))

        def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
            self._record.append({
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": stream,
            })
            return {"choices": [{"message": {"content": "ok"}}]}

    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", {"model": _FakeLLM(record), "path": "fake.gguf"})
    return record


def test_lab5_long_chat(fake_llm):
    """Large context with very long history messages – oldest should be dropped."""
    system = {"role": "system", "content": "System"}
    # 16 history messages, each 2500 chars (~625 tokens)
    history = [
        {"role": "assistant", "content": f"msg{i}" + "x" * 2500}
        for i in range(16)
    ]
    question = {"role": "user", "content": "short question"}
    messages = [system] + history + [question]

    asyncio.run(llama_engine.chat(messages))

    sent = fake_llm[0]["messages"]
    # First should be system, last should be the question
    assert sent[0]["role"] == "system"
    assert sent[-1]["role"] == "user"
    # Oldest history message must not be present
    assert all(m.get("content", "").startswith("msg0") == False for m in sent)
    # Fewer than 18 messages are sent (system + <=16 history + question)
    assert len(sent) < 18
    # Default max_tokens should be 2048
    assert fake_llm[0]["max_tokens"] == 2048


def test_oldest_first_drop(fake_llm):
    """Small context – big old message should be dropped in favor of newer one."""
    # Override n_ctx for this test
    llama_engine._STATE["model"].n_ctx = lambda: 3000  # usable ≈ 2936 tokens

    system = {"role": "system", "content": "Sys"}
    big_old = {"role": "assistant", "content": "big" + "x" * 5000}  # ~1250 tokens
    new_small = {"role": "assistant", "content": "small"}
    question = {"role": "user", "content": "q"}

    messages = [system, big_old, new_small, question]
    asyncio.run(llama_engine.chat(messages))

    sent = fake_llm[0]["messages"]
    # System must be first
    assert sent[0]["role"] == "system"
    # Big old message should be omitted
    assert all(msg["content"] != big_old["content"] for msg in sent)
    # New small message should be present
    assert any(msg["content"] == new_small["content"] for msg in sent)
    # Question should be last
    assert sent[-1]["role"] == "user"


def test_lowering_max_tokens(fake_llm):
    """Prompt is large but fits with reduced max_tokens; ensure reduction occurs."""
    llama_engine._STATE["model"].n_ctx = lambda: 600  # usable ≈ 536 tokens

    system = {"role": "system", "content": "Sys"}
    question = {"role": "user", "content": "q" * 400}  # ≈100 tokens
    messages = [system, question]

    asyncio.run(llama_engine.chat(messages, max_tokens=2048))

    sent = fake_llm[0]["messages"]
    # All messages should be present
    assert sent == messages
    sent_max = fake_llm[0]["max_tokens"]
    assert 256 <= sent_max < 2048
    # Compute prompt tokens with fake tokenizer
    tokenizer = lambda txt: list(txt[i:i+4] for i in range(0, len(txt), 4))
    prompt_tokens = len(tokenizer(system["role"])) + len(tokenizer(system["content"])) + \
                    len(tokenizer(question["role"])) + len(tokenizer(question["content"]))
    assert sent_max + prompt_tokens <= 536


def test_clear_error_min_max_tokens(fake_llm):
    """Prompt too large even after reduction; expect ValueError about minimum max_tokens."""
    llama_engine._STATE["model"].n_ctx = lambda: 400  # usable ≈ 336 tokens

    question = {"role": "user", "content": "q" * 400}  # ≈100 tokens, leaving <256 after reduction

    messages = [question]

    with pytest.raises(ValueError) as exc:
        asyncio.run(llama_engine.chat(messages, max_tokens=2048))
    assert "minimum max_tokens" in str(exc.value)