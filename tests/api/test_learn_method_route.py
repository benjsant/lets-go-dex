"""Tests for Learn Method API endpoints."""


def test_list_learn_methods(seeded_client):
    """GET /learn-methods/ returns all seeded learn methods."""
    response = seeded_client.get("/learn-methods/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    names = {m["name"] for m in data}
    assert names == {"level_up", "ct"}


def test_list_learn_methods_ordered_by_id(seeded_client):
    """Learn methods are returned ordered by id."""
    data = seeded_client.get("/learn-methods/").json()
    ids = [m["id"] for m in data]
    assert ids == sorted(ids)


def test_list_learn_methods_fields(seeded_client):
    """Each learn method has id and name."""
    data = seeded_client.get("/learn-methods/").json()
    for method in data:
        assert "id" in method
        assert "name" in method
        assert isinstance(method["id"], int)
        assert isinstance(method["name"], str)
