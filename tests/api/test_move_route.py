"""Tests for Move API endpoints."""


def test_list_moves(seeded_client):
    """GET /moves/ returns all seeded moves."""
    response = seeded_client.get("/moves/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    names = {m["name"] for m in data}
    assert "Flammèche" in names
    assert "Pistolet à O" in names


def test_list_moves_fields(seeded_client):
    """Each move in list has expected fields."""
    data = seeded_client.get("/moves/").json()
    flammeche = next(m for m in data if m["name"] == "Flammèche")
    assert flammeche["power"] == 40
    assert flammeche["accuracy"] == 100
    assert flammeche["type"] == "Feu"
    assert flammeche["category"] == "Spéciale"
    assert flammeche["priority"] == 0


def test_search_moves(seeded_client):
    """GET /moves/search?q= filters by name."""
    response = seeded_client.get("/moves/search", params={"q": "flamm"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Flammèche"


def test_search_moves_no_match(seeded_client):
    """Search returns empty list for unknown move."""
    response = seeded_client.get("/moves/search", params={"q": "tonnerre"})
    assert response.status_code == 200
    assert response.json() == []


def test_get_move_detail(seeded_client):
    """GET /moves/{id} returns full detail with description."""
    response = seeded_client.get("/moves/1")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Flammèche"
    assert data["description"] == "Attaque de feu basique."
    assert data["damage_type"] == "offensif"


def test_get_move_detail_pokemon_learners(seeded_client):
    """Move detail includes list of Pokémon that learn it."""
    data = seeded_client.get("/moves/1").json()
    learners = data["pokemon_learners"]
    # Flammèche: Salamèche (level_up) + Carapuce (ct)
    assert len(learners) == 2
    names = {entry["pokemon_name"] for entry in learners}
    assert "Salamèche" in names
    assert "Carapuce" in names


def test_get_move_detail_learner_methods(seeded_client):
    """Learners include correct learn method and level."""
    data = seeded_client.get("/moves/1").json()
    learners = data["pokemon_learners"]
    salameche = next(e for e in learners if e["pokemon_name"] == "Salamèche")
    assert salameche["learn_method"] == "level_up"
    assert salameche["learn_level"] == 7
    carapuce = next(e for e in learners if e["pokemon_name"] == "Carapuce")
    assert carapuce["learn_method"] == "ct"
    assert carapuce["learn_level"] is None


def test_get_move_detail_learners_sorted(seeded_client):
    """Learners are sorted by pokedex number."""
    data = seeded_client.get("/moves/1").json()
    learners = data["pokemon_learners"]
    pokedex_nums = [e["pokedex_number"] for e in learners]
    assert pokedex_nums == sorted(pokedex_nums)


def test_get_move_not_found(seeded_client):
    """GET /moves/999 returns 404."""
    response = seeded_client.get("/moves/999")
    assert response.status_code == 404
