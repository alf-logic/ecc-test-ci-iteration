"""Inventory management utilities for warehouse stock operations."""

from __future__ import annotations


def check_stock(
    product_id: str,
    warehouse_id: str,
    quantities: dict[str, dict[str, int]],
) -> int:
    """Return the available quantity for a product in a specific warehouse.

    Args:
        product_id: The product identifier to look up.
        warehouse_id: The warehouse identifier to check.
        quantities: Nested mapping of warehouse_id -> product_id -> quantity.

    Returns:
        The available quantity, or 0 if the product or warehouse is not found.

    ```gherkin
    Feature: check_stock

      Rule: Stock lookup across warehouses and products

        @ecc-id-scen-aa1001
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_quantity_when_product_exists_in_warehouse
        Scenario: Returns quantity when product exists in warehouse
          When called with a product and warehouse that both exist in quantities
          Then the result is the stored quantity for that product in that warehouse

        @ecc-id-scen-aa1002
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_zero_when_warehouse_not_found
        Scenario: Returns zero when warehouse not found
          When called with a warehouse identifier not present in quantities
          Then the result is zero

        @ecc-id-scen-aa1003
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_zero_when_product_not_found
        Scenario: Returns zero when product not found
          When called with a warehouse that exists but a product not in that warehouse
          Then the result is zero
    ```
    """
    warehouse: dict[str, int] | None = quantities.get(warehouse_id)
    if warehouse is None:
        return 0
    return warehouse.get(product_id, 0)


def reserve_stock(
    product_id: str,
    warehouse_id: str,
    amount: int,
    quantities: dict[str, dict[str, int]],
) -> bool:
    """Attempt to reserve stock for a product in a specific warehouse.

    Decrements the available quantity by the requested amount if sufficient
    stock exists. The quantities dict is modified in place.

    Args:
        product_id: The product identifier to reserve.
        warehouse_id: The warehouse to reserve from.
        amount: The number of units to reserve. Must be positive.
        quantities: Nested mapping of warehouse_id -> product_id -> quantity.

    Returns:
        True if the reservation succeeded, False if insufficient stock.

    Raises:
        ValueError: If amount is not positive.

    ```gherkin
    Feature: reserve_stock

      Rule: Successful and insufficient stock reservations

        @ecc-id-scen-bb2001
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_reserves_when_sufficient_stock
        Scenario: Reserves when sufficient stock
          When called with an amount less than or equal to the available quantity
          Then the result is True
          And the quantity for that product is decremented by the requested amount

        @ecc-id-scen-bb2002
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_false_when_insufficient_stock
        Scenario: Returns false when insufficient stock
          When called with an amount greater than the available quantity
          Then the result is False
          And the quantity for that product is unchanged

        @ecc-id-scen-bb2003
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_returns_false_when_product_missing
        Scenario: Returns false when product missing
          When called with a product not present in the warehouse
          Then the result is False

      Rule: Input validation for reservation amount

        @ecc-id-scen-bb2004
        @ecc-verified-by-unittest
        @ecc-unittest-name-test_raises_when_amount_not_positive
        Scenario: Raises when amount not positive
          When called with an amount of zero or negative
          Then a ValueError is raised
    ```
    """
    if amount <= 0:
        raise ValueError("amount must be positive")

    available: int = check_stock(product_id, warehouse_id, quantities)
    if available < amount:
        return False

    quantities[warehouse_id][product_id] -= amount
    return True
