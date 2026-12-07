
import pytest

from unittest.mock import patch

from tools.order_tools import (
    calculate_order_total,
    place_order
)


# Simulated restaurant menu
MOCK_MENU = [
    {
        "item_id": "F001",
        "item_name": "Chicken Biryani",
        "price": 350
    },
    {
        "item_id": "F007",
        "item_name": "Cold Drink",
        "price": 100
    }
]


# Simulated restaurant inventory
MOCK_INVENTORY = [
    {
        "item_id": "F001",
        "available_quantity": 25
    },
    {
        "item_id": "F007",
        "available_quantity": 50
    }
]


# Replace real database functions during testing
@pytest.fixture(autouse=True)
def mock_database():

    with patch(
        "tools.order_tools.get_menu_data",
        return_value=MOCK_MENU
    ), patch(
        "tools.order_tools.get_inventory_data",
        return_value=MOCK_INVENTORY
    ), patch(
        "tools.order_tools.connect_google_sheets",
        side_effect=AssertionError(
            "Live database writes are not allowed in tests."
        )
    ):

        yield


# Test correct order calculation
def test_correct_order_total():

    result = calculate_order_total([
        {
            "item_id": "F001",
            "quantity": 3
        },
        {
            "item_id": "F007",
            "quantity": 2
        }
    ])

    assert result["success"] is True
    assert result["grand_total"] == 1250


# Test insufficient stock
def test_insufficient_stock():

    result = calculate_order_total([
        {
            "item_id": "F001",
            "quantity": 100
        }
    ])

    assert result["success"] is False


# Test invalid quantities
@pytest.mark.parametrize(
    "quantity",
    [-1, 0, 1.5, "three", True, None]
)
def test_invalid_quantity(quantity):

    result = calculate_order_total([
        {
            "item_id": "F001",
            "quantity": quantity
        }
    ])

    assert result["success"] is False


# Test unknown food item
def test_unknown_food():

    result = calculate_order_total([
        {
            "item_id": "F999",
            "quantity": 1
        }
    ])

    assert result["success"] is False


# Test empty order
def test_empty_order():

    result = calculate_order_total([])

    assert result["success"] is False


# Test duplicate items
def test_duplicate_items():

    result = calculate_order_total([
        {
            "item_id": "F001",
            "quantity": 2
        },
        {
            "item_id": "F001",
            "quantity": 3
        }
    ])

    assert result["success"] is True
    assert result["grand_total"] == 1750
    assert len(result["items"]) == 1
    assert result["items"][0]["quantity"] == 5


# Test duplicate items exceeding stock
def test_duplicate_items_exceed_stock():

    result = calculate_order_total([
        {
            "item_id": "F001",
            "quantity": 15
        },
        {
            "item_id": "F001",
            "quantity": 15
        }
    ])

    assert result["success"] is False


# Test changed grand total
def test_changed_total():

    result = place_order(
        customer_name="Ali",
        customer_phone="03001234567",
        items=[
            {
                "item_id": "F001",
                "quantity": 1
            }
        ],
        confirmed_total=300
    )

    assert result["success"] is False


# Test individual prices changed
# while grand total remains the same
def test_changed_individual_prices():

    result = place_order(
        customer_name="Ali",
        customer_phone="03001234567",
        items=[
            {"item_id": "F001", "quantity": 1},
            {"item_id": "F007", "quantity": 1}
        ],
        confirmed_total=450,
        confirmed_items=[
            {
                "item_id": "F001",
                "quantity": 1,
                "unit_price": 300
            },
            {
                "item_id": "F007",
                "quantity": 1,
                "unit_price": 150
            }
        ]
    )

    assert result["success"] is False
