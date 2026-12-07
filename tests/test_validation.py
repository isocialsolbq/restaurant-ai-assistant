
import pytest

from tools.order_tools import (
    validate_customer_details
)


# Test valid phone number formats
@pytest.mark.parametrize(
    "phone",
    [
        "03001234567",
        "+923001234567",
        "0300-1234567",
        "0300 1234567",
        "00923001234567"
    ]
)
def test_valid_phone_numbers(phone):

    result = validate_customer_details(
        "Ali",
        phone
    )

    assert result["success"] is True

    assert result["customer_phone"] == "03001234567"


# Test invalid phone numbers
@pytest.mark.parametrize(
    "phone",
    [
        "",
        "12345",
        "abc123",
        "030012345",
        "030012345678",
        "04001234567",
        None
    ]
)
def test_invalid_phone_numbers(phone):

    result = validate_customer_details(
        "Ali",
        phone
    )

    assert result["success"] is False


# Test invalid customer names
@pytest.mark.parametrize(
    "name",
    [
        "",
        " ",
        "A",
        "12345",
        None
    ]
)
def test_invalid_names(name):

    result = validate_customer_details(
        name,
        "03001234567"
    )

    assert result["success"] is False


# Test Urdu customer name
def test_urdu_customer_name():

    result = validate_customer_details(
        "محمد علی",
        "03001234567"
    )

    assert result["success"] is True
