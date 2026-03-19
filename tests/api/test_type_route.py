"""Tests for Type API endpoints."""


def test_list_types(seeded_client):
    """GET /types/ returns all seeded types."""
    response = seeded_client.get("/types/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 4
    names = {t["name"] for t in data}
    assert names == {"Feu", "Eau", "Plante", "Normal"}


def test_get_effectiveness_matrix(seeded_client):
    """GET /types/effectiveness returns type matchup rules."""
    response = seeded_client.get("/types/effectiveness")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 6  # 6 rules seeded
    # Check Feu > Plante (×2)
    feu_plante = next(
        r for r in data
        if r["attacking_type"] == "Feu" and r["defending_type"] == "Plante"
    )
    assert feu_plante["multiplier"] == 2.0


def test_get_type_detail(seeded_client):
    """GET /types/{id} returns offensive and defensive matchups."""
    response = seeded_client.get("/types/1")  # Feu
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Feu"


def test_type_detail_offensive(seeded_client):
    """Feu is super effective against Plante, not effective against Eau."""
    data = seeded_client.get("/types/1").json()
    assert "Plante" in data["super_effective_against"]
    assert "Eau" in data["not_effective_against"]


def test_type_detail_defensive(seeded_client):
    """Feu is weak to Eau, resistant to Plante."""
    data = seeded_client.get("/types/1").json()
    assert "Eau" in data["weak_to"]
    assert "Plante" in data["resistant_to"]


def test_type_detail_eau(seeded_client):
    """Eau offensive: super effective against Feu, not effective against Plante."""
    data = seeded_client.get("/types/2").json()
    assert data["name"] == "Eau"
    assert "Feu" in data["super_effective_against"]
    assert "Plante" in data["not_effective_against"]


def test_type_not_found(seeded_client):
    """GET /types/999 returns 404."""
    response = seeded_client.get("/types/999")
    assert response.status_code == 404
