"""Tests for Pokemon description ETL module."""

from unittest.mock import MagicMock, patch


def test_clean_text_removes_form_feeds():
    """Clean text should normalize whitespace and remove form feeds."""
    from etl.scripts.etl_descriptions import _clean_text

    raw = "Il lance des\fboules de feu\net brûle  tout."
    result = _clean_text(raw)
    assert "\f" not in result
    assert "\n" not in result
    assert "  " not in result
    assert result == "Il lance des boules de feu et brûle tout."


def test_fetch_french_description_preferred_version():
    """Should prefer lets-go-pikachu version over others."""
    from etl.scripts.etl_descriptions import _fetch_french_description

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "flavor_text_entries": [
            {"flavor_text": "Texte X", "language": {"name": "fr"}, "version": {"name": "x"}},
            {
                "flavor_text": "Texte LGP",
                "language": {"name": "fr"},
                "version": {"name": "lets-go-pikachu"},
            },
        ]
    }

    with patch("etl.scripts.etl_descriptions.requests.get", return_value=mock_response):
        with patch("etl.scripts.etl_descriptions.time.sleep"):
            result = _fetch_french_description(1)

    assert result == "Texte LGP"


def test_fetch_french_description_fallback():
    """Should fallback to last FR entry if no preferred version."""
    from etl.scripts.etl_descriptions import _fetch_french_description

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "flavor_text_entries": [
            {"flavor_text": "Premier", "language": {"name": "fr"}, "version": {"name": "red"}},
            {"flavor_text": "Dernier FR", "language": {"name": "fr"}, "version": {"name": "blue"}},
        ]
    }

    with patch("etl.scripts.etl_descriptions.requests.get", return_value=mock_response):
        with patch("etl.scripts.etl_descriptions.time.sleep"):
            result = _fetch_french_description(1)

    assert result == "Dernier FR"


def test_fetch_french_description_returns_none_on_failure():
    """Should return None after exhausting retries."""
    from etl.scripts.etl_descriptions import _fetch_french_description

    mock_response = MagicMock()
    mock_response.status_code = 404

    with patch("etl.scripts.etl_descriptions.requests.get", return_value=mock_response):
        with patch("etl.scripts.etl_descriptions.time.sleep"):
            result = _fetch_french_description(999)

    assert result is None
