"""The direct LM Studio adapter against a local fake server (5.1, 5.8)."""

import json

import pytest
from lmstudio_fake import FakeLMStudio, model
from runkit import CallPhase, FakeClock, add_run, reads, step_states

from dreaming import config, run
from dreaming.backends import BackendError, InputTooLarge, lmstudio
from dreaming.errors import DreamingError

RUN = "dream-20261115-090000-abcd"
SCHEMA = {
    "type": "object",
    "properties": {"value": {"type": "integer"}},
    "required": ["value"],
    "additionalProperties": False,
}


@pytest.fixture
def server():
    fake = FakeLMStudio().start()
    fake.answer = {"value": 7}
    yield fake
    fake.stop()


def make_cfg(url, model_id="qwen3", **sections):
    return config.build_config(
        {
            "backends": {
                "local": {
                    "harness": "lmstudio",
                    "model": model_id,
                    "base_url": url,
                    "context_tokens": 32_768,
                }
            },
            "roles": {
                "reader": {"backends": ["local"]},
                "reviewer": {"backends": ["local"]},
            },
            **sections,
        }
    )


def backend(cfg, home, run_id=RUN):
    return lmstudio.LMStudioBackend(cfg, "local", home=home, run_id=run_id)


def test_a_call_returns_the_reply_usage_and_the_run_as_its_thread(server, home):
    result = backend(make_cfg(server.url), home).call("reader", "read this", SCHEMA, [])
    assert result.output == {"value": 7}
    assert (result.tokens_in, result.tokens_out) == (12, 4)
    assert result.session_ref == RUN
    assert result.model == "qwen3"
    (chat,) = server.chats()
    assert chat["model"] == "qwen3"
    assert chat["messages"] == [{"role": "user", "content": "read this"}]
    assert chat["response_format"]["type"] == "json_schema"
    assert chat["response_format"]["json_schema"]["schema"] == SCHEMA


def test_without_structured_output_the_schema_is_only_in_the_prompt(server, home):
    """A reasoning model under a schema grammar answers before it thinks (Q145)."""
    cfg = make_cfg(server.url)
    cfg["backends"]["local"]["structured_output"] = False
    result = backend(cfg, home).call("reader", "read this", SCHEMA, [])
    assert result.output == {"value": 7}
    (chat,) = server.chats()
    assert "response_format" not in chat


def test_the_run_id_leads_the_body_so_a_truncated_log_entry_keeps_it(server, home):
    """LM Studio's log cuts long bodies; the run id must survive the cut (5.8)."""
    backend(make_cfg(server.url), home).call("reader", "x" * 50_000, SCHEMA, [])
    (body,) = server.bodies
    head = f'{{"client_metadata": {{"thread_id": "{RUN}"}}'.encode()
    assert body.startswith(head)
    assert RUN.encode() in body[: len(head)]


def test_the_context_is_read_from_the_loaded_model_on_every_call(server, home):
    local = backend(make_cfg(server.url), home)
    local.call("reader", "p", SCHEMA, [])
    assert local.context_tokens == 32_768
    server.models = [model("qwen3", context=8_192)]
    local.call("reader", "p", SCHEMA, [])
    assert local.context_tokens == 8_192


def test_an_input_larger_than_the_loaded_context_is_not_sent(server, home):
    server.models = [model("qwen3", context=1_000)]
    with pytest.raises(InputTooLarge) as excinfo:
        backend(make_cfg(server.url), home).call("reader", "x" * 8_000, SCHEMA, [])
    assert "1000-token context" in excinfo.value.message
    assert server.bodies == []


# LM Studio 0.4.28's reply to a prompt longer than the loaded context.
OVERFLOW = (
    400,
    '{"error":"The number of tokens to keep from the initial prompt is greater '
    "than the context length. Try to load the model with a larger context "
    'length, or provide a shorter input"}',
)


def test_a_prompt_the_server_finds_too_long_is_too_large_for_the_backend(server, home):
    """The estimate passed the prompt, but the model's tokenizer counted more
    tokens than the context holds (Q154, Q155)."""
    server.replies = [OVERFLOW]
    with pytest.raises(InputTooLarge) as excinfo:
        backend(make_cfg(server.url), home).call("reader", "p", SCHEMA, [])
    assert "greater than the context length" in excinfo.value.message


def test_a_prompt_too_long_fails_only_its_input_and_the_dream_goes_on(server, db, home):
    """Regression: with LM Studio as the reader's only backend, one refused part
    made the backend unavailable and ended the dream partial (Q155). The server
    refuses the first two requests: before the fix both went to read:1, its
    retry, and the run ended partial."""
    server.replies = [OVERFLOW, OVERFLOW]
    cfg = make_cfg(server.url)
    run_id = add_run(db, RUN, cfg=cfg)
    runner = run.Runner(
        db,
        home,
        run_id,
        cfg,
        phases={"read": CallPhase("reader")},
        backends={"local": backend(cfg, home, run_id)},
        planner=reads(3, review=False),
        clock=FakeClock(),
    )
    assert runner.execute() == "complete"
    assert step_states(db, run_id) == {
        "read:1": "failed",
        "read:2": "failed",
        "read:3": "done",
    }
    # One request each: a refused input is not sent again, and the backend
    # still takes the inputs after it.
    assert len(server.chats()) == 3


@pytest.mark.parametrize(
    "models",
    [
        [model("qwen3", state="not-loaded")],
        [model("other")],
        [],
    ],
)
def test_a_model_that_is_not_loaded_is_a_failed_call(server, home, models):
    """Dreaming never loads a model, so nothing is sent for LM Studio to load
    on demand."""
    server.models = models
    with pytest.raises(BackendError) as excinfo:
        backend(make_cfg(server.url), home).call("reader", "p", SCHEMA, [])
    assert "not loaded" in excinfo.value.message
    assert server.bodies == []


def test_without_a_configured_model_the_loaded_chat_model_is_used(server, home):
    server.models = [
        model("nomic-embed", kind="embeddings"),
        model("idle", state="not-loaded"),
        model("gemma-4", context=16_384, kind="vlm"),
    ]
    local = backend(make_cfg(server.url, model_id=""), home)
    local.call("reader", "p", SCHEMA, [])
    assert server.chats()[0]["model"] == "gemma-4"
    assert local.context_tokens == 16_384


def test_tool_using_roles_are_refused(server, home):
    with pytest.raises(DreamingError) as excinfo:
        backend(make_cfg(server.url), home).call("researcher", "p", SCHEMA, ["read"])
    assert excinfo.value.code == "invalid_config"
    assert server.bodies == []
    with pytest.raises(DreamingError):
        make_cfg(server.url, roles={"researcher": {"backends": ["local"]}})


def test_errors_carry_the_raw_server_text(server, home):
    server.replies = [(400, '{"error": "Model unloaded mid-request"}')]
    with pytest.raises(BackendError) as excinfo:
        backend(make_cfg(server.url), home).call("reader", "p", SCHEMA, [])
    assert "HTTP 400" in excinfo.value.message
    assert "Model unloaded mid-request" in excinfo.value.message
    # Only a context overflow is put down to the input (Q155).
    assert not isinstance(excinfo.value, InputTooLarge)


def test_an_unreachable_server_is_a_failed_call(home):
    with pytest.raises(BackendError) as excinfo:
        backend(make_cfg("http://127.0.0.1:9"), home).call("reader", "p", SCHEMA, [])
    assert excinfo.value.message.startswith("local:")


def test_a_reply_that_is_not_json_is_returned_as_text(server, home):
    server.replies = [{"choices": [{"message": {"content": "sure, here it is"}}]}]
    result = backend(make_cfg(server.url), home).call("reader", "p", SCHEMA, [])
    assert result.output == "sure, here it is"
    assert (result.tokens_in, result.tokens_out) == (None, None)


def test_a_fenced_json_reply_is_returned_as_its_value(server, home):
    """The 8-bit reasoning model without structured output answered this way
    (Q147); read as text, the reply failed its schema and the review was lost."""
    fenced = '\n\n```json\n{\n  "value": 7\n}\n```'
    server.replies = [{"choices": [{"message": {"content": fenced}}]}]
    cfg = make_cfg(server.url)
    cfg["backends"]["local"]["structured_output"] = False
    result = backend(cfg, home).call("reviewer", "p", SCHEMA, [])
    assert result.output == {"value": 7}


def test_a_call_past_its_timeout_fails(server, home):
    server.delay = 3
    cfg = make_cfg(server.url, thresholds={"call_timeout_seconds": 1})
    with pytest.raises(BackendError):
        backend(cfg, home).call("reader", "p", SCHEMA, [])


def test_the_timeout_starts_again_with_every_piece_of_the_reply(server, home):
    """A slow model is not a silent one: the whole reply takes longer than the
    limit, but no wait for its next piece does. A local review ran 1,735 s
    against a 1,800 s limit and two earlier attempts were cut off."""
    server.pause = 0.6
    cfg = make_cfg(server.url, thresholds={"call_timeout_seconds": 1})
    result = backend(cfg, home).call("reader", "p", SCHEMA, [])
    assert result.output == {"value": 7}
    assert (result.tokens_in, result.tokens_out) == (12, 4)


def test_a_reply_that_goes_silent_part_way_fails(server, home):
    server.pause = 3
    cfg = make_cfg(server.url, thresholds={"call_timeout_seconds": 1})
    with pytest.raises(BackendError) as excinfo:
        backend(cfg, home).call("reader", "p", SCHEMA, [])
    assert "timed out" in excinfo.value.message


def test_a_reply_cut_off_before_its_end_fails(server, home):
    server.cut = True
    with pytest.raises(BackendError) as excinfo:
        backend(make_cfg(server.url), home).call("reader", "p", SCHEMA, [])
    assert "ended before it was complete" in excinfo.value.message


def test_the_reply_is_bounded_by_the_loaded_context(server, home):
    backend(make_cfg(server.url), home).call("reader", "p", SCHEMA, [])
    (chat,) = server.chats()
    assert chat["max_tokens"] == 32_768
    assert chat["stream"] is True


def test_a_backend_with_its_own_timeout_outlasts_the_threshold(server, home):
    server.delay = 2
    server.answer = {"value": 1}
    cfg = make_cfg(server.url, thresholds={"call_timeout_seconds": 1})
    cfg["backends"]["local"]["call_timeout_seconds"] = 30
    assert backend(cfg, home).call("reader", "p", SCHEMA, []).output == {"value": 1}


def test_the_calls_row_names_the_run_as_the_session(server, db, home):
    """The calls row and the server log both carry the run id, which is how the
    dream's own LM Studio requests are excluded from selection (1.5)."""
    server.answer = {"value": 1}
    server.usage = None
    cfg = make_cfg(server.url)
    run_id = add_run(db, RUN, cfg=cfg)
    runner = run.Runner(
        db,
        home,
        run_id,
        cfg,
        phases={"read": CallPhase("reader")},
        backends={"local": backend(cfg, home, run_id)},
        planner=reads(1, review=False),
        clock=FakeClock(),
    )
    assert runner.execute() == "complete"
    (row,) = db.execute("SELECT * FROM calls").fetchall()
    assert row["session_ref"] == RUN
    assert row["outcome"] == "ok"
    # LM Studio reported no usage, so the call is counted by estimate (1.2).
    assert row["usage_estimated"] == 1
    assert json.loads(server.bodies[0])["client_metadata"]["thread_id"] == RUN
