"""Guardrail: block likely Whisper-hallucinated actuator commands.

2026-12-02 incidents: false ola_fantasma wake + 1.1s/1.9s silence produced
"Desliga o luz...." and turned off two Tuya lights. The guard rejects
actuator commands when audio is too short or no_speech_prob is high.
"""

import types

import assistant
from assistant import PhantasmaPipeline


class _FakePipelineCfg:
    stt_actuator_guard_min_s = 2.0
    stt_actuator_guard_no_speech_prob = 0.6


def _guard(obj, text, audio_seconds, meta):
    return PhantasmaPipeline._stt_actuator_guard(obj, text, audio_seconds, meta)


def _fake_assistant():
    obj = types.SimpleNamespace()
    obj._is_actuator_command = PhantasmaPipeline._is_actuator_command
    return obj


def test_actuator_command_detects_power_verbs():
    assert PhantasmaPipeline._is_actuator_command("Desliga o luz.")
    assert PhantasmaPipeline._is_actuator_command("liga a luz da sala")
    assert PhantasmaPipeline._is_actuator_command("acende o candeeiro")
    assert PhantasmaPipeline._is_actuator_command("apaga tudo")


def test_actuator_command_ignores_read_only_and_chatter():
    assert not PhantasmaPipeline._is_actuator_command("como está o sensor do quarto")
    assert not PhantasmaPipeline._is_actuator_command("que horas são")
    assert not PhantasmaPipeline._is_actuator_command("conta uma história")


def test_guard_blocks_short_actuator_audio(monkeypatch):
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_min_s", 2.0)
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_no_speech_prob", 0.6)
    reason = _guard(_fake_assistant(), "Desliga o luz.", 1.1, {"no_speech_prob": 0.1})
    assert reason is not None
    assert "audio=" in reason


def test_guard_blocks_high_no_speech_prob(monkeypatch):
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_min_s", 2.0)
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_no_speech_prob", 0.6)
    reason = _guard(_fake_assistant(), "Desliga o luz.", 3.5, {"no_speech_prob": 0.91})
    assert reason is not None
    assert "no_speech_prob" in reason


def test_guard_allows_legitimate_long_clear_audio(monkeypatch):
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_min_s", 2.0)
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_no_speech_prob", 0.6)
    reason = _guard(_fake_assistant(), "Desliga o luz.", 2.6, {"no_speech_prob": 0.02})
    assert reason is None


def test_guard_ignores_non_actuator_even_when_suspicious(monkeypatch):
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_min_s", 2.0)
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_no_speech_prob", 0.6)
    reason = _guard(_fake_assistant(), "como está o tempo", 1.0, {"no_speech_prob": 0.99})
    assert reason is None


def test_guard_disabled_when_thresholds_zero(monkeypatch):
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_min_s", 0.0)
    monkeypatch.setattr(assistant.config.pipeline, "stt_actuator_guard_no_speech_prob", 0.0)
    reason = _guard(_fake_assistant(), "Desliga o luz.", 0.5, {"no_speech_prob": 0.99})
    assert reason is None
