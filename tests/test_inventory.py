"""Tests for inventory.py — one test per Gherkin scenario."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from inventory import check_stock, reserve_stock


# --- check_stock tests ---


def test_returns_quantity_when_product_exists_in_warehouse() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 50, "prod-b": 10}}

    # When called with a product and warehouse that both exist
    result: int = check_stock("prod-a", "wh-1", quantities)

    # Then the result is the stored quantity
    assert result == 50


def test_returns_zero_when_warehouse_not_found() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 50}}

    # When called with a warehouse not present
    result: int = check_stock("prod-a", "wh-999", quantities)

    # Then the result is zero
    assert result == 0


def test_returns_zero_when_product_not_found() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 50}}

    # When called with a product not in that warehouse
    result: int = check_stock("prod-x", "wh-1", quantities)

    # Then the result is zero
    assert result == 0


# --- reserve_stock tests ---


def test_reserves_when_sufficient_stock() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 50}}

    # When called with amount <= available
    result: bool = reserve_stock("prod-a", "wh-1", 30, quantities)

    # Then True and quantity decremented
    assert result is True
    assert quantities["wh-1"]["prod-a"] == 20


def test_returns_false_when_insufficient_stock() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 5}}

    # When called with amount > available
    result: bool = reserve_stock("prod-a", "wh-1", 10, quantities)

    # Then False and quantity unchanged
    assert result is False
    assert quantities["wh-1"]["prod-a"] == 5


def test_returns_false_when_product_missing() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 50}}

    # When product not in warehouse
    result: bool = reserve_stock("prod-x", "wh-1", 1, quantities)

    # Then False
    assert result is False


def test_raises_when_amount_not_positive() -> None:
    quantities: dict[str, dict[str, int]] = {"wh-1": {"prod-a": 50}}

    # When amount is zero or negative
    with pytest.raises(ValueError):
        reserve_stock("prod-a", "wh-1", 0, quantities)

    with pytest.raises(ValueError):
        reserve_stock("prod-a", "wh-1", -5, quantities)
