"""Tests for Form API endpoints."""


def test_list_forms(seeded_client):
    """GET /forms/ returns all seeded forms."""
    response = seeded_client.get("/forms/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    names = {f["name"] for f in data}
    assert names == {"base", "alola", "mega"}


def test_list_forms_ordered_by_id(seeded_client):
    """Forms are returned ordered by id."""
    data = seeded_client.get("/forms/").json()
    ids = [f["id"] for f in data]
    assert ids == sorted(ids)


def test_list_forms_fields(seeded_client):
    """Each form has id and name."""
    data = seeded_client.get("/forms/").json()
    for form in data:
        assert "id" in form
        assert "name" in form
        assert isinstance(form["id"], int)
        assert isinstance(form["name"], str)
