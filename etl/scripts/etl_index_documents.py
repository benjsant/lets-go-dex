"""Phase 8: Index documents for RAG vector search.

Creates document chunks from:
    - Pokemon descriptions (from DB)
    - Type effectiveness rules
    - Move details
    - Evolution conditions

Each chunk is embedded using sentence-transformers and stored in pgvector.
Re-runnable: updates existing chunks if content changed.
"""

import os

from sqlalchemy.orm import Session, joinedload

from core.db.session import SessionLocal
from core.models import (
    DocumentChunk,
    EvolutionCondition,
    Move,
    PokemonDescription,
    PokemonSpecies,
    Type,
    TypeEffectiveness,
)

_embedding_model = None


def _get_model():
    """Load the sentence-transformers model once and reuse it."""
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        model_name = os.getenv("RAG_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        print(f"  Loading embedding model: {model_name}")
        _embedding_model = SentenceTransformer(model_name)
    return _embedding_model


def _embed(text: str) -> list[float]:
    return _get_model().encode(text).tolist()


def _upsert_chunk(db: Session, source: str, title: str, content: str) -> bool:
    """Insert or update a document chunk. Returns True if created or updated."""
    existing = db.query(DocumentChunk).filter_by(source=source, title=title).first()
    if existing:
        if existing.content != content:
            existing.content = content
            existing.embedding = _embed(content)
            return True
        return False
    db.add(DocumentChunk(
        source=source,
        title=title,
        content=content,
        embedding=_embed(content),
    ))
    return True


def run():
    """Index all documents for RAG search."""
    db: Session = SessionLocal()
    try:
        total = 0
        total += _index_pokemon_descriptions(db)
        total += _index_type_effectiveness(db)
        total += _index_moves(db)
        total += _index_evolution_conditions(db)
        db.commit()
        print(f"  Indexed {total} document chunks total")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def _index_pokemon_descriptions(db: Session) -> int:
    """Index Pokemon descriptions as document chunks."""
    from core.models import Pokemon
    rows = (
        db.query(PokemonDescription, PokemonSpecies)
        .join(Pokemon, PokemonDescription.pokemon_id == Pokemon.id)
        .join(PokemonSpecies, Pokemon.species_id == PokemonSpecies.id)
        .filter(PokemonDescription.language == "fr")
        .all()
    )
    count = 0
    for desc, species in rows:
        if _upsert_chunk(db, "pokemon_description", species.name_fr, desc.text):
            count += 1
    print(f"    Pokemon descriptions: {count} chunks")
    return count


def _index_type_effectiveness(db: Session) -> int:
    """Index type effectiveness rules as document chunks."""
    types_map = {t.id: t.name for t in db.query(Type).all()}
    rules = db.query(TypeEffectiveness).all()

    super_effective, not_effective, immune = [], [], []
    for rule in rules:
        atk = types_map.get(rule.attacking_type_id, "?")
        dfd = types_map.get(rule.defending_type_id, "?")
        mult = float(rule.multiplier)
        if mult == 2.0:
            super_effective.append(f"{atk} est super efficace contre {dfd}")
        elif mult == 0.5:
            not_effective.append(f"{atk} n'est pas très efficace contre {dfd}")
        elif mult == 0.0:
            immune.append(f"{atk} n'a aucun effet sur {dfd}")

    count = 0
    for items, title in [
        (super_effective, "Types super efficaces"),
        (not_effective,   "Types pas très efficaces"),
        (immune,          "Immunités de type"),
    ]:
        if items:
            content = ". ".join(items) + "."
            if _upsert_chunk(db, "type_effectiveness", title, content):
                count += 1

    print(f"    Type effectiveness: {count} chunks")
    return count


def _index_moves(db: Session) -> int:
    """Index move information as document chunks."""
    moves = db.query(Move).all()
    count = 0
    for move in moves:
        parts = [f"La capacité {move.name}"]
        if move.power:
            parts.append(f"a une puissance de {move.power}")
        if move.accuracy:
            parts.append(f"et une précision de {move.accuracy}%")
        if move.description:
            parts.append(f". {move.description}")
        content = " ".join(parts)
        if _upsert_chunk(db, "move", f"move_{move.id}", content):
            count += 1
    print(f"    Moves: {count} chunks")
    return count


def _index_evolution_conditions(db: Session) -> int:
    """Index evolution conditions as document chunks grouped by from-species."""
    conditions = (
        db.query(EvolutionCondition)
        .options(
            joinedload(EvolutionCondition.from_species),
            joinedload(EvolutionCondition.to_species),
        )
        .all()
    )

    # Group by from_species so each Pokemon gets one chunk
    by_species: dict[int, list[EvolutionCondition]] = {}
    for cond in conditions:
        by_species.setdefault(cond.from_species_id, []).append(cond)

    count = 0
    for species_id, evos in by_species.items():
        from_name = evos[0].from_species.name_fr
        lines = []
        for evo in evos:
            to_name = evo.to_species.name_fr
            if evo.trigger == "level_up" and evo.min_level:
                condition = f"au niveau {evo.min_level}"
            elif evo.trigger == "use_item" and evo.item_name_fr:
                condition = f"avec une {evo.item_name_fr}"
            elif evo.trigger == "trade":
                condition = "par échange"
            elif evo.trigger == "friendship":
                condition = "par amitié"
            else:
                condition = "par évolution"
            lines.append(f"{from_name} évolue en {to_name} {condition}")

        content = ". ".join(lines) + "."
        if _upsert_chunk(db, "evolution", f"evolution_{species_id}", content):
            count += 1

    print(f"    Evolution conditions: {count} chunks")
    return count
