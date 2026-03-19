"""Scrapy pipelines for persisting Pokemon data."""

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from core.db.session import engine
from core.models import LearnMethod, Move, PokemonMove, PokemonDescription
from pokepedia_scraper.items import PokemonDescriptionItem, PokemonMoveItem


class PokemonMovePipeline:
    """Scrapy pipeline for persisting Pokemon move learnsets."""

    def open_spider(self, spider) -> None:
        """Initialize database session and reference caches."""
        self.session: Session = Session(engine)
        self.learn_method_cache = {
            lm.name: lm.id
            for lm in self.session.execute(select(LearnMethod)).scalars()
        }
        self.move_cache = {
            move.name.lower(): move.id
            for move in self.session.execute(select(Move)).scalars()
        }

    def close_spider(self, spider) -> None:
        """Commit pending changes and close the database session."""
        try:
            self.session.commit()
        except Exception as exc:
            spider.logger.warning("[CLOSE SPIDER COMMIT ERROR] %s", exc)
            self.session.rollback()
        finally:
            self.session.close()

    def process_item(self, item, spider):
        """Process a single scraped Pokemon move item."""
        if not isinstance(item, PokemonMoveItem):
            return item

        try:
            item.validate()
        except Exception as exc:
            spider.logger.warning("[ITEM INVALID] %s -> %s", exc, dict(item))
            return item

        move_name = item["move_name"].strip().lower().replace("\u2019", "'")

        move_id = self.move_cache.get(move_name)
        if not move_id:
            spider.logger.info("[MOVE NOT FOUND] %s", item["move_name"])
            return item

        learn_method_id = self.learn_method_cache.get(item["learn_method"])
        if not learn_method_id:
            spider.logger.info("[LEARN METHOD NOT FOUND] %s", item["learn_method"])
            return item

        stmt = (
            insert(PokemonMove)
            .values(
                pokemon_id=item["pokemon_id"],
                move_id=move_id,
                learn_method_id=learn_method_id,
                learn_level=item.get("learn_level"),
            )
            .on_conflict_do_update(
                index_elements=["pokemon_id", "move_id", "learn_method_id"],
                set_={"learn_level": item.get("learn_level")},
            )
        )

        try:
            self.session.execute(stmt)
            self.session.flush()
        except Exception as exc:
            spider.logger.warning("[UPSERT ERROR] %s -> %s", dict(item), exc)
            self.session.rollback()

        return item


class PokemonDescriptionPipeline:
    """Scrapy pipeline for persisting Pokemon descriptions from Pokepedia."""

    def open_spider(self, spider) -> None:
        """Initialize database session."""
        self.session: Session = Session(engine)

    def close_spider(self, spider) -> None:
        """Commit pending changes and close the database session."""
        try:
            self.session.commit()
        except Exception as exc:
            spider.logger.warning("[CLOSE SPIDER COMMIT ERROR] %s", exc)
            self.session.rollback()
        finally:
            self.session.close()

    def process_item(self, item, spider):
        """Process a single scraped description item."""
        if not isinstance(item, PokemonDescriptionItem):
            return item

        try:
            item.validate()
        except Exception as exc:
            spider.logger.warning("[ITEM INVALID] %s -> %s", exc, dict(item))
            return item

        pokemon_id = item["pokemon_id"]
        language = item.get("language", "fr")
        text = item["text"].strip()

        # Upsert: update existing description or insert new one
        existing = (
            self.session.query(PokemonDescription)
            .filter_by(pokemon_id=pokemon_id, language=language)
            .first()
        )

        if existing:
            if existing.text != text:
                existing.text = text
                # Reset audio_path so TTS will regenerate
                existing.audio_path = None
                spider.logger.info(
                    "[UPDATED] pokemon_id=%s old_len=%d new_len=%d",
                    pokemon_id,
                    len(existing.text),
                    len(text),
                )
            else:
                spider.logger.debug("[UNCHANGED] pokemon_id=%s", pokemon_id)
        else:
            self.session.add(
                PokemonDescription(
                    pokemon_id=pokemon_id,
                    language=language,
                    text=text,
                )
            )
            spider.logger.info("[CREATED] pokemon_id=%s len=%d", pokemon_id, len(text))

        try:
            self.session.flush()
        except Exception as exc:
            spider.logger.warning(
                "[UPSERT ERROR] pokemon_id=%s -> %s", pokemon_id, exc
            )
            self.session.rollback()

        return item
