from dataclasses import asdict

import requests

from config import API_BASE_URL
# from example import payload
from models.user import User


def test_registration_success(new_user):
    # def test_registration_success():
    # payload = {
    #     "username": unique_email,
    #     "password":"Aa123456!"
    # }

    # user = User(
    #     username=unique_email,
    #     password="Aa123456!"
    # )
    # payload = asdict(user)

    payload = asdict(new_user)
    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert "token" in body
    assert len(body["token"])>0

# негативные 1) по юзернейм - 1 пустое, 2 unique_email без @, 3 без спецсимвола, 2) то же самое по пассворду

def test_registration_invalid_email():
    # payload = {
    #     "username": "emailgmail.com",
    #     "password": "Aa123456!"
    # }
    user = User(
        username="testgmail.com",
        password="Aa123456!"
    )
    payload = asdict(user)

    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    body = response.json()
    assert "username" in body["message"]
    assert body["status"] == 400
    assert body["error"] == "Bad Request"

def test_registration_invalid_password(unique_email):
    # payload = {
    #     "username": unique_email,
    #     "password": "aa123456!"
    # }
    user = User(
        username=unique_email,
        password="aa123456!"
    )
    payload = asdict(user)

    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    body = response.json()
    assert "password" in body["message"]
    assert body["status"] == 400
    assert body["error"] == "Bad Request"

#############

def test_registration_empty_email():
    user = User(
        username="",
        password="Aa123456!"
    )
    payload = asdict(user)

    response = requests.post(
        f"{API_BASE_URL}/v1/user/registration/usernamepassword",
        json=payload
    )

    assert response.status_code == 400
    body = response.json()
    assert "username" in body["message"]


def test_registration_empty_password(unique_email):
    user = User(
        username=unique_email,
        password=""
    )
    payload = asdict(user)

    response = requests.post(
        f"{API_BASE_URL}/v1/user/registration/usernamepassword",
        json=payload
    )

    assert response.status_code == 400
    body = response.json()
    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert "message" not in body

    # assert "password" in body["message"]  # нет ключа message (message отсутствует)
    # возникает KeyError (запрос с пустым паролем отклонён)


def test_registration_duplicate_user(unique_email):
    user = User(
        username=unique_email,
        password="Aa123456!"
    )
    payload = asdict(user)

    first_response = requests.post(
        f"{API_BASE_URL}/v1/user/registration/usernamepassword",
        json=payload
    )
    assert first_response.status_code == 200

    second_response = requests.post(
        f"{API_BASE_URL}/v1/user/registration/usernamepassword",
        json=payload
    )
    assert second_response.status_code == 409