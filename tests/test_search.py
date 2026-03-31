"""Tests for search.py — one test per Gherkin scenario."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from search import fuzzy_match, rank_results


# --- fuzzy_match tests ---


def test_returns_candidates_above_threshold() -> None:
    candidates: list[str] = ["apple", "applet", "banana", "grape"]

    # When some candidates exceed similarity threshold
    result: list[str] = fuzzy_match("apple", candidates, threshold=0.5)

    # Then result contains matches above threshold in original order
    assert "apple" in result
    assert "applet" in result
    assert "banana" not in result


def test_returns_empty_when_none_match() -> None:
    candidates: list[str] = ["xyz", "zzz"]

    # When no candidate meets threshold
    result: list[str] = fuzzy_match("apple", candidates, threshold=0.8)

    # Then empty list
    assert result == []


def test_empty_query_or_candidates_returns_empty() -> None:
    # When empty query
    result_empty_query: list[str] = fuzzy_match("", ["apple", "banana"])
    assert result_empty_query == []

    # When empty candidates
    result_empty_candidates: list[str] = fuzzy_match("apple", [])
    assert result_empty_candidates == []


# --- rank_results tests ---


def test_priority_matches_come_first() -> None:
    matches: list[str] = ["banana pie", "apple tart", "cherry jam", "apple sauce"]
    priority_terms: list[str] = ["apple"]

    # When some matches contain priority terms
    result: list[str] = rank_results(matches, priority_terms)

    # Then priority matches come first, order preserved within groups
    assert result == ["apple tart", "apple sauce", "banana pie", "cherry jam"]


def test_no_priority_terms_preserves_order() -> None:
    matches: list[str] = ["banana", "apple", "cherry"]

    # When empty priority terms
    result: list[str] = rank_results(matches, [])

    # Then original order preserved
    assert result == ["banana", "apple", "cherry"]


def test_empty_matches_returns_empty() -> None:
    # When empty matches
    result: list[str] = rank_results([], ["apple"])

    # Then empty list
    assert result == []
