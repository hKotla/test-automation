import requests
import pytest
import os

BASE_URL = "https://restful-booker.herokuapp.com"

pytestmark = [pytest.mark.api, pytest.mark.regression]

@pytest.fixture(scope="session")
def auth_token():
    response = requests.post(
        f"{BASE_URL}/auth",
        json={"username": os.environ["BOOKER_USERNAME"], 
              "password": os.environ["BOOKER_PASSWORD"]},
    )
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"
    return response.json()["token"]

@pytest.fixture
def created_booking(auth_token):
    new_booking = {
        "firstname": "Hari",
        "lastname": "Tester",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2027-01-10",
            "checkout": "2027-01-15"
        },
        "additionalneeds": "Breakfast",
    }
    response = requests.post(f"{BASE_URL}/booking", json=new_booking)
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"
    booking_id = response.json()["bookingid"]

    yield booking_id

    cleanup_response = requests.delete(
        f"{BASE_URL}/booking/{booking_id}",
        headers={"Cookie": f"token={auth_token}"},
    )

    # The Restful Booker API returns 201 for a successful deletion, but it may also return 405 if the booking was already deleted or if the method is not allowed. We accept both as valid outcomes for cleanup.
    assert cleanup_response.status_code in (201, 405)

def test_get_all_bookings():
    response = requests.get(f"{BASE_URL}/booking")

    assert response.status_code == 200

    bookings = response.json()
    assert len(bookings) > 0, "Expected at least one booking in the response"


def test_create_booking():
    new_booking = {
        "firstname": "Hari",
        "lastname": "Tester",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2027-01-10",
            "checkout": "2027-01-15"
        },
        "additionalneeds": "Breakfast"
    }

    response = requests.post(f"{BASE_URL}/booking", json=new_booking)

    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    body = response.json()
    assert "bookingid" in body, "Response should contain bookingid"
    assert body["booking"] == new_booking

def test_update_booking(created_booking, auth_token):

    update_response = requests.patch(
        f"{BASE_URL}/booking/{created_booking}",
        json={"firstname": "Hari Updated Booking"},
        headers={"Cookie": f"token={auth_token}"},
    )

    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["firstname"] == "Hari Updated Booking"
    assert updated["lastname"] == "Tester"

def test_delete_booking(created_booking, auth_token):

    delete_response = requests.delete(
        f"{BASE_URL}/booking/{created_booking}",
        headers={"Cookie": f"token={auth_token}"},
    )
    assert delete_response.status_code == 201

    get_response = requests.get(f"{BASE_URL}/booking/{created_booking}")
    assert get_response.status_code == 404

def test_get_nonexistent_booking():
    response = requests.get(f"{BASE_URL}/booking/999999999")
    assert response.status_code == 404


def test_update_booking_with_invalid_token(created_booking):
    response = requests.patch(
        f"{BASE_URL}/booking/{created_booking}",
        json={"firstname": "Hacked"},
        headers={"Cookie": "token=invalidtoken"},
    )
    assert response.status_code == 403


def test_create_booking_with_missing_fields():
    response = requests.post(
        f"{BASE_URL}/booking",
        json={"firstname": "OnlyFirst"},
    )
    # Restful Booker returns 500 here; a well-built API should return 400 Bad Request
    assert response.status_code == 500