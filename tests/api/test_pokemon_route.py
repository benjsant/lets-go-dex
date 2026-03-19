"""Tests for Pokemon API endpoints."""


def test_list_pokemon(seeded_client):
    """GET /pokemon/ returns all seeded Pokémon."""
    response = seeded_client.get("/pokemon/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    names = {p["name"] for p in data}
    assert "Salamèche" in names
    assert "Carapuce" in names


def test_list_pokemon_has_types(seeded_client):
    """Each Pokémon in list includes its types."""
    response = seeded_client.get("/pokemon/")
    data = response.json()
    salameche = next(p for p in data if p["name"] == "Salamèche")
    assert salameche["types"] == ["Feu"]
    assert salameche["form_name"] == "base"


def test_search_pokemon(seeded_client):
    """GET /pokemon/search?q= filters by French name."""
    response = seeded_client.get("/pokemon/search", params={"q": "sala"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Salamèche"


def test_search_pokemon_no_match(seeded_client):
    """Search returns empty list for unknown name."""
    response = seeded_client.get("/pokemon/search", params={"q": "pikachu"})
    assert response.status_code == 200
    assert response.json() == []


def test_search_pokemon_case_insensitive(seeded_client):
    """Search is case-insensitive."""
    response = seeded_client.get("/pokemon/search", params={"q": "CARAPUCE"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_pokemon_detail(seeded_client):
    """GET /pokemon/{id} returns full detail."""
    response = seeded_client.get("/pokemon/1")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Salamèche"
    assert data["pokedex_number"] == 4
    assert data["form"] == "base"
    assert data["types"] == ["Feu"]
    assert data["height_m"] == 0.6
    assert data["weight_kg"] == 8.5
    assert data["sprite_url"] is not None


def test_get_pokemon_detail_stats(seeded_client):
    """Detail includes stats."""
    data = seeded_client.get("/pokemon/1").json()
    stats = data["stats"]
    assert stats["hp"] == 39
    assert stats["attack"] == 52
    assert stats["speed"] == 65


def test_get_pokemon_detail_description(seeded_client):
    """Detail includes French description."""
    data = seeded_client.get("/pokemon/1").json()
    assert data["description"] == "Il préfère les choses chaudes."


def test_get_pokemon_detail_moves(seeded_client):
    """Detail includes move learnset."""
    data = seeded_client.get("/pokemon/1").json()
    assert len(data["moves"]) == 1
    move = data["moves"][0]
    assert move["move_name"] == "Flammèche"
    assert move["learn_method"] == "level_up"
    assert move["learn_level"] == 7


def test_get_pokemon_detail_weaknesses(seeded_client):
    """Salamèche (Feu) should be weak to Eau."""
    data = seeded_client.get("/pokemon/1").json()
    weak_types = [w["type_name"] for w in data["weaknesses"]]
    assert "Eau" in weak_types


def test_get_pokemon_detail_resistances(seeded_client):
    """Salamèche (Feu) should resist Plante."""
    data = seeded_client.get("/pokemon/1").json()
    resist_types = [r["type_name"] for r in data["resistances"]]
    assert "Plante" in resist_types


def test_get_pokemon_not_found(seeded_client):
    """GET /pokemon/999 returns 404."""
    response = seeded_client.get("/pokemon/999")
    assert response.status_code == 404
