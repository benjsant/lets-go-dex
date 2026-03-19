"""SQL tool for the RAG agent — queries the Pokemon database directly."""

from sqlalchemy import text
from sqlalchemy.orm import Session


ALLOWED_TABLES = {
    "pokemon", "pokemon_species", "pokemon_stat", "pokemon_type",
    "type", "type_effectiveness", "move", "move_category",
    "pokemon_move", "learn_method", "form",
}

SCHEMA_DESCRIPTION = """
Available tables and columns:

pokemon_species: id, pokedex_number, name_fr, name_en
pokemon: id, species_id, name_pokeapi, name_pokepedia, form_id, height_m, weight_kg, sprite_url
pokemon_stat: pokemon_id, hp, attack, defense, sp_attack, sp_defense, speed
pokemon_type: pokemon_id, type_id, slot
type: id, name
type_effectiveness: attacking_type_id, defending_type_id, multiplier
move: id, name, power, accuracy, description, category_id, damage_type, priority, type_id
move_category: id, name (Physique, Spéciale, Statut)
pokemon_move: id, pokemon_id, move_id, learn_method_id, learn_level
learn_method: id, name (level_up, ct, move_tutor, etc.)
form: id, name (base, alola, mega_x, mega_y, starter)

Key joins:
- pokemon.species_id → pokemon_species.id
- pokemon_type.type_id → type.id
- move.type_id → type.id
- pokemon_move.pokemon_id → pokemon.id
- pokemon_move.move_id → move.id
"""


def execute_safe_query(db: Session, sql: str) -> list[dict]:
    """Execute a read-only SQL query against the Pokemon database.

    Only SELECT statements are allowed. Returns results as list of dicts.
    """
    import re

    sql_clean = sql.strip().rstrip(";")

    # Reject multiple statements (semicolons in the middle)
    if ";" in sql_clean:
        return [{"error": "Multiple statements are not allowed"}]

    if not sql_clean.upper().startswith("SELECT"):
        return [{"error": "Only SELECT queries are allowed"}]

    # Strip SQL comments before checking for forbidden keywords
    sql_no_comments = re.sub(r"/\*.*?\*/", " ", sql_clean, flags=re.DOTALL)
    sql_no_comments = re.sub(r"--[^\n]*", " ", sql_no_comments)
    sql_upper = sql_no_comments.upper()

    forbidden = {"INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "EXEC", "EXECUTE"}
    for keyword in forbidden:
        if re.search(rf"\b{keyword}\b", sql_upper):
            return [{"error": f"Forbidden keyword: {keyword}"}]

    try:
        result = db.execute(text(sql_clean))
        columns = list(result.keys())
        rows = [dict(zip(columns, row)) for row in result.fetchall()]
        return rows[:100]
    except Exception as e:
        return [{"error": str(e)}]
