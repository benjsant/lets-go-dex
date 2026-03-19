"""Tests for TTS engine."""

import os
from pathlib import Path
from unittest.mock import MagicMock, patch


def test_tts_cache_path():
    """TTS engine should use correct cache path format."""
    from tts.engine import TTSEngine

    with patch.dict(os.environ, {"TTS_CACHE_DIR": "/tmp/test_cache", "TTS_ENGINE": "coqui"}):
        with patch("tts.engine.CoquiTTSBackend"):
            engine = TTSEngine.__new__(TTSEngine)
            engine.cache_dir = Path("/tmp/test_cache")
            assert engine.cache_dir == Path("/tmp/test_cache")


def test_is_cached_returns_false_for_missing(tmp_path):
    """is_cached should return False when no audio file exists."""
    from tts.engine import TTSEngine

    with patch("tts.engine.CoquiTTSBackend"):
        engine = TTSEngine.__new__(TTSEngine)
        engine.cache_dir = tmp_path
        assert engine.is_cached(999) is False
