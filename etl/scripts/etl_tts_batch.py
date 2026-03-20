"""Phase 9: Batch-generate TTS audio for all Pokemon descriptions.

Generates WAV audio files for every Pokemon description that doesn't
already have a cached audio file. Updates audio_path in the database.
"""

from __future__ import annotations

import logging

from core.db.session import SessionLocal
from core.models import PokemonDescription

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
LOGGER = logging.getLogger(__name__)


def run():
    """Generate TTS audio for all descriptions missing audio."""
    from tts.engine import TTSEngine

    engine = TTSEngine()
    db = SessionLocal()

    try:
        descriptions = (
            db.query(PokemonDescription)
            .filter_by(language="fr")
            .all()
        )

        generated = skipped = errors = 0

        for desc in descriptions:
            if engine.is_cached(desc.pokemon_id):
                cache_path = engine.cache_dir / f"pokemon_{desc.pokemon_id}_fr.wav"
                if not desc.audio_path:
                    desc.audio_path = str(cache_path)
                skipped += 1
                continue

            try:
                audio_path = engine.generate(
                    text=desc.text,
                    pokemon_id=desc.pokemon_id,
                )
                desc.audio_path = str(audio_path)
                generated += 1
                LOGGER.info(
                    "Generated audio for Pokemon %s (%d/%d)",
                    desc.pokemon_id, generated + skipped, len(descriptions),
                )
            except Exception as exc:
                LOGGER.error(
                    "TTS failed for Pokemon %s: %s", desc.pokemon_id, exc,
                )
                errors += 1

        db.commit()
        print(
            f"  TTS batch: {generated} generated, "
            f"{skipped} cached, {errors} errors"
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
