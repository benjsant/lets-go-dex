"""Database guard for Pokemon evolution conditions."""

from sqlalchemy.orm import Session

from core.models import EvolutionCondition

from .utils import commit_if_needed


def upsert_evolution_condition(
    session: Session,
    *,
    from_species_id: int,
    to_species_id: int,
    trigger: str,
    min_level: int | None = None,
    item_name: str | None = None,
    item_name_fr: str | None = None,
    auto_commit: bool = False,
) -> tuple[EvolutionCondition, bool]:
    """Insert or update an evolution condition between two species."""
    ec = (
        session.query(EvolutionCondition)
        .filter_by(from_species_id=from_species_id, to_species_id=to_species_id)
        .one_or_none()
    )

    if ec:
        ec.trigger = trigger
        ec.min_level = min_level
        ec.item_name = item_name
        ec.item_name_fr = item_name_fr
        commit_if_needed(session, auto_commit)
        return ec, False

    ec = EvolutionCondition(
        from_species_id=from_species_id,
        to_species_id=to_species_id,
        trigger=trigger,
        min_level=min_level,
        item_name=item_name,
        item_name_fr=item_name_fr,
    )
    session.add(ec)
    commit_if_needed(session, auto_commit)
    return ec, True
