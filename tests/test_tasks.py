import sys
from pathlib import Path
from unittest.mock import Mock, patch

import requests

# Ensure the project root is importable when running `pytest` directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from task1_nlp_cleaner import analyze_tickets, clean_tickets, preprocess_text
from task2_api_client import fetch_posts


def test_clean_tickets_dedupes_and_cleans():
    raw = [
        {"ticket_id": "T-1", "category": "IT", "query": " Reset <br>VPN?? ", "status": "open"},
        {"ticket_id": "T-1", "category": "IT", "query": " Duplicate ", "status": "open"},
        {"ticket_id": "T-2", "category": "HR", "query": "   ", "status": "open"},
        {"ticket_id": "T-3", "category": "IT", "query": None, "status": "open"},
    ]

    result = clean_tickets(raw)

    assert len(result) == 1
    assert result[0]["ticket_id"] == "T-1"
    assert result[0]["query"] == "Reset VPN??"


def test_clean_tickets_invalid_first_keeps_later_valid():
    raw = [
        {"ticket_id": "T-1", "category": "IT", "query": None, "status": "open"},
        {"ticket_id": "T-1", "category": "IT", "query": "Valid retry", "status": "open"},
    ]

    result = clean_tickets(raw)

    assert len(result) == 1
    assert result[0]["query"] == "Valid retry"


def test_preprocess_text_and_stemming():
    text = "How is my Wi-Fi flickering after updates?"

    assert preprocess_text(text) == ["wi", "fi", "flickering", "updates"]
    assert preprocess_text(text, stem=True) == ["wi", "fi", "flicker", "update"]


def test_analyze_tickets_counts_tiebreak_and_saves(tmp_path):
    cleaned = [
        {"ticket_id": "T-1", "category": "IT", "query": "VPN reset"},
        {"ticket_id": "T-2", "category": "HR", "query": "VPN policy"},
    ]
    out_file = tmp_path / "cleaned_tickets.json"

    summary = analyze_tickets(cleaned, output_path=str(out_file))

    assert summary["category_counts"] == {"IT": 1, "HR": 1}
    # "vpn" appears twice; "policy" and "reset" tie at 1 so "policy" comes first alphabetically
    assert summary["top_keywords"] == [("vpn", 2), ("policy", 1), ("reset", 1)]
    assert out_file.exists()


def test_fetch_posts_success_limits_to_five():
    fake_posts = [
        {"id": i, "title": f" Title {i} ", "body": "line one\nline two"}
        for i in range(1, 8)
    ]
    mock_response = Mock()
    mock_response.json.return_value = fake_posts
    mock_response.raise_for_status.return_value = None

    with patch("task2_api_client.requests.get", return_value=mock_response):
        docs = fetch_posts("https://example.com/posts", timeout=5)

    assert len(docs) == 5
    assert docs[0] == {
        "doc_id": 1,
        "title": "Title 1",
        "content": "line one line two",
        "word_count": 4,
    }


def test_fetch_posts_returns_fallback_on_timeout():
    with patch(
        "task2_api_client.requests.get",
        side_effect=requests.exceptions.Timeout("timed out"),
    ):
        docs = fetch_posts("https://example.com/posts", timeout=1)

    assert len(docs) == 2
    assert set(docs[0].keys()) == {"doc_id", "title", "content", "word_count"}


def test_fetch_posts_returns_fallback_on_connection_error():
    with patch(
        "task2_api_client.requests.get",
        side_effect=requests.exceptions.ConnectionError("unreachable"),
    ):
        docs = fetch_posts("https://example.com/posts", timeout=1)

    assert len(docs) == 2
    assert docs[0]["doc_id"] == -1


def test_fetch_posts_returns_fallback_on_http_error():
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("500 Server Error")

    with patch("task2_api_client.requests.get", return_value=mock_response):
        docs = fetch_posts("https://example.com/posts", timeout=1)

    assert len(docs) == 2
    assert docs[0]["doc_id"] == -1


def test_fetch_posts_returns_fallback_on_invalid_json():
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.side_effect = ValueError("No JSON")

    with patch("task2_api_client.requests.get", return_value=mock_response):
        docs = fetch_posts("https://example.com/posts", timeout=1)

    assert len(docs) == 2
    assert docs[0]["doc_id"] == -1


def test_fetch_posts_returns_fallback_on_non_list_json():
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {"message": "unexpected object"}

    with patch("task2_api_client.requests.get", return_value=mock_response):
        docs = fetch_posts("https://example.com/posts", timeout=1)

    assert len(docs) == 2
    assert docs[0]["doc_id"] == -1


def test_fetch_posts_returns_fallback_on_missing_post_fields():
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = [{"id": 1, "title": "Missing body"}]

    with patch("task2_api_client.requests.get", return_value=mock_response):
        docs = fetch_posts("https://example.com/posts", timeout=1)

    assert len(docs) == 2
    assert docs[0]["doc_id"] == -1
