"""Search utilities for text matching and result ranking."""

from __future__ import annotations


def fuzzy_match(
    query: str,
    candidates: list[str],
    threshold: float = 0.6,
) -> list[str]:
    """Return candidates that match the query above a similarity threshold.

    Uses character-level set overlap (Jaccard-like) to compute similarity.

    Args:
        query: The search query string.
        candidates: List of candidate strings to match against.
        threshold: Minimum similarity score (0.0 to 1.0) to include a match.

    Returns:
        A list of matching candidates in their original order.

    ```gherkin
    Feature: fuzzy_match

      Rule: Similarity matching and threshold filtering

        @ecc-id-scen-cc3001
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_candidates_above_threshold
        Scenario: Returns candidates above threshold
          When called with a query and candidates where some exceed the similarity threshold
          Then the result contains only those candidates whose similarity meets or exceeds the threshold
          And the result preserves the original candidate order

        @ecc-id-scen-cc3002
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_empty_when_none_match
        Scenario: Returns empty when none match
          When called with a query and candidates where no candidate meets the threshold
          Then the result is an empty list

        @ecc-id-scen-cc3003
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_empty_query_or_candidates_returns_empty
        Scenario: Empty query or candidates returns empty
          When called with an empty query or an empty candidates list
          Then the result is an empty list
    ```
    """
    if not query or not candidates:
        return []

    query_chars: set[str] = set(query.lower())
    matches: list[str] = []

    for candidate in candidates:
        candidate_chars: set[str] = set(candidate.lower())
        union: set[str] = query_chars | candidate_chars
        if not union:
            continue
        intersection: set[str] = query_chars & candidate_chars
        similarity: float = len(intersection) / len(union)
        if similarity >= threshold:
            matches.append(candidate)

    return matches


def rank_results(
    matches: list[str],
    priority_terms: list[str],
) -> list[str]:
    """Sort matched results so those containing priority terms appear first.

    Within each group (priority and non-priority), the original order is
    preserved.

    Args:
        matches: List of matched strings to rank.
        priority_terms: Terms that boost a match to the front of results.

    Returns:
        A new list with priority matches first, then remaining matches.

    ```gherkin
    Feature: rank_results

      Rule: Priority-based ranking with order preservation

        @ecc-id-scen-dd4001
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_priority_matches_come_first
        Scenario: Priority matches come first
          When called with matches and priority terms where some matches contain priority terms
          Then the result places matches containing priority terms before non-priority matches
          And the relative order within each group is preserved

        @ecc-id-scen-dd4002
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_no_priority_terms_preserves_order
        Scenario: No priority terms preserves order
          When called with an empty priority terms list
          Then the result matches the original order exactly

        @ecc-id-scen-dd4003
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_empty_matches_returns_empty
        Scenario: Empty matches returns empty
          When called with an empty matches list
          Then the result is an empty list
    ```
    """
    if not priority_terms:
        return list(matches)

    lowered_terms: list[str] = [term.lower() for term in priority_terms]
    priority: list[str] = []
    rest: list[str] = []

    for match in matches:
        match_lower: str = match.lower()
        if any(term in match_lower for term in lowered_terms):
            priority.append(match)
        else:
            rest.append(match)

    return priority + rest
