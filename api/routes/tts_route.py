"""REST endpoints for TTS audio generation."""

import logging
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from core.db.session import get_db
from core.models import PokemonDescription

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tts", tags=["tts"])


@router.get("/pokemon/{pokemon_id}/audio")
def get_pokemon_audio(pokemon_id: int, db: Session = Depends(get_db)):
    """Get or generate TTS audio for a Pokemon description."""
    desc = (
        db.query(PokemonDescription)
        .filter_by(pokemon_id=pokemon_id, language="fr")
        .first()
    )
    if not desc:
        raise HTTPException(status_code=404, detail="No description found for this Pokemon")

    if desc.audio_path and Path(desc.audio_path).is_file():
        return FileResponse(desc.audio_path, media_type="audio/wav")

    # Generate audio on-the-fly
    from tts.engine import tts_engine

    try:
        audio_path = tts_engine.generate(text=desc.text, pokemon_id=pokemon_id)
    except Exception as exc:
        logger.error("TTS generation failed for Pokemon %s: %s", pokemon_id, exc)
        raise HTTPException(status_code=503, detail="Audio generation failed")

    desc.audio_path = str(audio_path)
    db.commit()

    return FileResponse(audio_path, media_type="audio/wav")


@router.post("/pokemon/{pokemon_id}/regenerate")
def regenerate_audio(pokemon_id: int, db: Session = Depends(get_db)):
    """Force regenerate TTS audio for a Pokemon."""
    desc = (
        db.query(PokemonDescription)
        .filter_by(pokemon_id=pokemon_id, language="fr")
        .first()
    )
    if not desc:
        raise HTTPException(status_code=404, detail="No description found")

    from tts.engine import tts_engine

    try:
        audio_path = tts_engine.generate(text=desc.text, pokemon_id=pokemon_id, force=True)
    except Exception as exc:
        logger.error("TTS regeneration failed for Pokemon %s: %s", pokemon_id, exc)
        raise HTTPException(status_code=503, detail="Audio regeneration failed")

    desc.audio_path = str(audio_path)
    db.commit()

    return {"status": "regenerated", "audio_path": str(audio_path)}
