"""TTS engine for generating Pokemon description audio.

Supports multiple backends:
    - coqui: Local Coqui TTS (free, open source)
    - elevenlabs: ElevenLabs API (high quality, paid)
"""

import logging
import os
from pathlib import Path
from typing import Protocol

logger = logging.getLogger(__name__)


class TTSBackend(Protocol):
    """Protocol for TTS backends."""

    def synthesize(self, text: str, output_path: Path) -> Path: ...


class CoquiTTSBackend:
    """Coqui TTS backend (local, free)."""

    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or os.getenv(
            "TTS_MODEL", "tts_models/fr/mai/tacotron2-DDC"
        )
        self._tts = None

    @property
    def tts(self):
        if self._tts is None:
            from TTS.api import TTS

            self._tts = TTS(model_name=self.model_name)
            logger.info("Coqui TTS loaded: %s", self.model_name)
        return self._tts

    def synthesize(self, text: str, output_path: Path) -> Path:
        """Generate audio from text."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.tts.tts_to_file(text=text, file_path=str(output_path))
        except Exception as exc:
            logger.error("TTS synthesis failed for %s: %s", output_path, exc)
            if output_path.exists():
                output_path.unlink()
            raise
        logger.info("Audio generated: %s", output_path)
        return output_path


class TTSEngine:
    """Main TTS engine with caching."""

    def __init__(self):
        self.cache_dir = Path(os.getenv("TTS_CACHE_DIR", "data/audio_cache"))
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        engine_type = os.getenv("TTS_ENGINE", "coqui")
        if engine_type == "coqui":
            self.backend: TTSBackend = CoquiTTSBackend()
        else:
            raise ValueError(f"Unknown TTS engine: {engine_type}")

    def generate(self, text: str, pokemon_id: int, force: bool = False) -> Path:
        """Generate or retrieve cached audio for a Pokemon."""
        cache_path = self.cache_dir / f"pokemon_{pokemon_id}_fr.wav"

        if cache_path.exists() and not force:
            logger.info("Cache hit: %s", cache_path)
            return cache_path

        return self.backend.synthesize(text=text, output_path=cache_path)

    def is_cached(self, pokemon_id: int) -> bool:
        """Check if audio is already cached."""
        return (self.cache_dir / f"pokemon_{pokemon_id}_fr.wav").exists()

    def batch_generate(self, items: list[dict]) -> list[Path]:
        """Generate audio for multiple Pokemon."""
        paths = []
        for item in items:
            path = self.generate(
                text=item["text"],
                pokemon_id=item["pokemon_id"],
            )
            paths.append(path)
        return paths


# Singleton instance
tts_engine = TTSEngine()
