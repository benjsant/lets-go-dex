"""Scrapy items for Pokemon data scraped from Pokepedia."""

import scrapy


class PokemonMoveItem(scrapy.Item):
    """Scrapy item representing a Pokemon move acquisition rule."""

    pokemon_id = scrapy.Field()
    move_name = scrapy.Field()
    learn_method = scrapy.Field()
    learn_level = scrapy.Field()

    def validate(self):
        """Validate and normalize item fields."""
        if not self.get("pokemon_id"):
            raise ValueError("Missing required field: pokemon_id")
        if not self.get("move_name"):
            raise ValueError("Missing required field: move_name")
        if not self.get("learn_method"):
            raise ValueError("Missing required field: learn_method")

        learn_level = self.get("learn_level")
        if learn_level is not None:
            try:
                self["learn_level"] = int(learn_level)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid learn_level value: {learn_level}") from exc

        return self


class PokemonDescriptionItem(scrapy.Item):
    """Scrapy item representing a Pokemon description scraped from Pokepedia."""

    pokemon_id = scrapy.Field()
    language = scrapy.Field()
    text = scrapy.Field()

    def validate(self):
        """Validate item fields."""
        if not self.get("pokemon_id"):
            raise ValueError("Missing required field: pokemon_id")
        if not self.get("text"):
            raise ValueError("Missing required field: text")
        if not self.get("language"):
            self["language"] = "fr"
        return self
