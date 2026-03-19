"""Scrapy spider for extracting Pokemon descriptions from Pokepedia.

Scrapes the "Descriptions du Pokédex" section on each Pokemon's Pokepedia page,
targeting the Let's Go Pikachu/Évoli entry.

URL strategy:
  - base + alola + starter forms → /NomPokepedia/Génération_7
  - mega forms → /NomPokepedia (main page, no /Génération_7)

Idempotent: pipeline upserts descriptions.
"""

from __future__ import annotations

import scrapy
from sqlalchemy.orm import Session

from core.db.session import engine
from core.models import Form, Pokemon, PokemonSpecies
from pokepedia_scraper.items import PokemonDescriptionItem


class LetsGoDescriptionsSpider(scrapy.Spider):
    """Spider for scraping LGPE Pokédex descriptions from Pokepedia."""

    name = "letsgo_descriptions"
    allowed_domains = ["pokepedia.fr"]

    def start_requests(self):
        """Generate requests for all Pokemon, adapting URL per form type."""
        with Session(engine) as session:
            form_ids = {form.name: form.id for form in session.query(Form).all()}
            mega_form_ids = {
                form_ids[name]
                for name in ("mega", "mega_x", "mega_y")
                if name in form_ids
            }
            starter_form_id = form_ids.get("starter")

            pokemons = (
                session.query(Pokemon)
                .join(PokemonSpecies, Pokemon.species_id == PokemonSpecies.id)
                .all()
            )

            for pokemon in pokemons:
                if not pokemon.name_pokepedia:
                    continue

                is_mega = pokemon.form_id in mega_form_ids
                is_starter = pokemon.form_id == starter_form_id

                if is_mega:
                    # Mega pages use the French species name as URL
                    # e.g. "Méga-Florizarre", "Méga-Dracaufeu X" → "Méga-Dracaufeu_X"
                    mega_page = pokemon.species.name_fr.replace(" ", "_")
                    url = f"https://www.pokepedia.fr/{mega_page}"
                else:
                    url = f"https://www.pokepedia.fr/{pokemon.name_pokepedia}/Génération_7"

                dont_filter = is_starter

                self.logger.info(
                    "[START] id=%s name=%s mega=%s",
                    pokemon.id,
                    pokemon.name_pokepedia,
                    is_mega,
                )

                yield scrapy.Request(
                    url=url,
                    callback=self.parse_description,
                    dont_filter=dont_filter,
                    meta={
                        "pokemon_id": pokemon.id,
                        "pokemon_name": pokemon.name_pokepedia,
                    },
                )

    def parse_description(self, response):
        """Extract Let's Go Pikachu/Évoli Pokédex description."""
        pokemon_id = response.meta["pokemon_id"]
        pokemon_name = response.meta["pokemon_name"]

        # Locate the "Descriptions du Pokédex" section heading
        # This anchors our search to avoid grabbing text from other sections
        desc_header = response.xpath(
            '//*[@id="Descriptions_du_Pokédex"]'
            ' | //*[@id="Descriptions_du_Pok.C3.A9dex"]'
        )

        # Strategy 1: <dl>/<dt>/<dd> format (most common on /Génération_7 pages)
        # Restrict to dt elements AFTER the Pokédex descriptions heading
        if desc_header:
            dt_nodes = desc_header.xpath(
                'following::dt[contains(., "Let\'s Go")]'
            )
        else:
            dt_nodes = response.xpath(
                '//dt[contains(., "Let\'s Go")]'
            )

        for dt in dt_nodes:
            dd = dt.xpath("following-sibling::dd[1]")
            if not dd:
                continue
            text = dd.xpath("normalize-space(.)").get()
            if text and len(text) > 20:
                text = self._clean_description(text)
                self.logger.info(
                    "[FOUND] id=%s name=%s len=%d",
                    pokemon_id,
                    pokemon_name,
                    len(text),
                )
                yield PokemonDescriptionItem(
                    pokemon_id=pokemon_id,
                    language="fr",
                    text=text,
                )
                return

        # Strategy 2: Paragraph format (Mega pages without /Génération_7)
        # The link to "Let's Go" is followed by a <p> with the description
        # MUST be after the Descriptions du Pokédex heading
        if desc_header:
            lgpe_links = desc_header.xpath(
                'following::a[contains(@title, "Let\'s Go, Pikachu et Let\'s Go")][1]'
            )
        else:
            lgpe_links = response.xpath(
                '//a[contains(@title, "Let\'s Go, Pikachu et Let\'s Go")]'
            )

        for link in lgpe_links:
            parent = link.xpath("..")
            if not parent:
                continue
            next_p = parent.xpath("following-sibling::p[1]")
            if not next_p:
                next_p = parent.xpath("following::p[1]")
            if not next_p:
                continue
            text = next_p.xpath("normalize-space(.)").get()
            if text and len(text) > 20:
                text = self._clean_description(text)
                self.logger.info(
                    "[FOUND-PARA] id=%s name=%s len=%d",
                    pokemon_id,
                    pokemon_name,
                    len(text),
                )
                yield PokemonDescriptionItem(
                    pokemon_id=pokemon_id,
                    language="fr",
                    text=text,
                )
                return

        self.logger.warning(
            "[NOT FOUND] id=%s name=%s url=%s",
            pokemon_id,
            pokemon_name,
            response.url,
        )

    @staticmethod
    def _clean_description(text: str) -> str:
        """Clean scraped description text."""
        return (
            text
            .replace("\u00a0", " ")  # non-breaking space
            .replace("\u2019", "'")  # curly apostrophe
            .replace("  ", " ")
            .strip()
        )
