import uuid
from dataclasses import asdict

import requests
import pytest

from config import API_BASE_URL
from example import response, payload


# from example import response


def test_get_contacts_without_token():
    response = requests.get(f"{API_BASE_URL}/v1/contacts")
    assert response.status_code == 403

def test_get_contacts_with_token_success(auth_headers):
    response = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    assert response.status_code == 200

    body = response.json()
    assert  "contacts" in body
    assert isinstance(body["contacts"], list)


@pytest.mark.parametrize(
 "auth_token",[
        pytest.param("Bearer 12345ertryrt",id="Bearer token"),
        pytest.param("Bearer ",id="Bearer token empty"),
        pytest.param("Basic 12345ertryrt",id="Bearer token wrong"),
    ]
)
def test_get_contacts_with_format_token(auth_token):
    response = requests.get(f"{API_BASE_URL}/v1/contacts", headers={"Authorization": auth_token})
    assert response.status_code == 401
    assert "message" in response.json()


@pytest.mark.parametrize(
    "req_fields", [
        "name","lastName","address"
    ]
)
def test_add_contact_with_req_fields(auth_headers, contact_data, req_fields):
    payload = asdict(contact_data)
    del payload[req_fields]
    response = requests.post(f"{API_BASE_URL}/v1/contacts", json=payload, headers=auth_headers)

    assert response.status_code == 400
    assert req_fields in response.json()["message"]


@pytest.mark.parametrize(
    "field,bad_field",[
       pytest.param("name","",id="is_empty_name"),
        pytest.param("lastName","",id="is_empty_lastName"),
        pytest.param("address","",id="is_empty_address"),
        pytest.param("phone","12345",id="phone_is_too_short"),
        pytest.param("phone","123451234512345123",id="phone_is_too_long"),
        pytest.param("phone","123456Hg",id="letters_phone"),
        pytest.param("phone","  123 +  ",id="phone_with_spaces"),
        pytest.param("email","testgmail.com",id="email_without @"),

    ]
)
def test_add_contact_with_bad_field(auth_headers, contact_data, field, bad_field):
    payload = asdict(contact_data)
    payload[field] = bad_field
    response = requests.post(f"{API_BASE_URL}/v1/contacts", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert field in response.json()["message"]


def test_add_contact_without_token(contact_data):
    response = requests.post(f"{API_BASE_URL}/v1/contacts",json=asdict(contact_data))
    assert response.status_code == 403

@pytest.mark.parametrize(
    "missing_fields",[ "id","name","lastName","address"
    ]
)
def test_update_contact_with_req_fields(auth_headers, created_contact, missing_fields):

    del created_contact[missing_fields]
    response = requests.put(f"{API_BASE_URL}/v1/contacts", json=created_contact, headers=auth_headers)

    assert response.status_code == 400
    assert missing_fields in response.json()["message"]


def test_delete_contact(auth_headers):
    delete_response = requests.delete(f"{API_BASE_URL}/v1/contacts/{uuid.uuid4()}", headers=auth_headers)
    assert delete_response.status_code == 400
    assert "not found" in delete_response.json()["message"]

def test_delete_contact_without_token(created_contact):
    response = requests.delete(f"{API_BASE_URL}/v1/contacts", json=created_contact)
    assert response.status_code == 403





# def test_add_contact(auth_headers):
# def test_add_contact(auth_headers, unique_email):
#     new_contact = {
#         "name": "Kristina",
#         "lastName": "Tomash",
#         # "email": "test123@gmail.com",
#         "email": unique_email,
#         "phone": "0534343434",
#         "address": "street,123",
#         "description": "QA"
#
#     }
def test_add_contact(auth_headers, contact_data):
    new_contact = asdict(contact_data)
    response = requests.post(f"{API_BASE_URL}/v1/contacts", json=new_contact,headers=auth_headers)
    assert response.status_code == 200
    assert "Contact" in response.json()["message"]


    list_contacts = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    assert list_contacts.status_code == 200
    # мы проверяем успешность ответа сервера до того, как пытаемся извлечь из него JSON и список контактов
    contactsList = list_contacts.json()["contacts"]

    contactsMatching = [
        contact
        for contact in contactsList
        if contact["name"] == new_contact["name"]
           and contact["lastName"] == new_contact["lastName"]
           and contact["email"] == new_contact["email"]
           and contact["phone"] == new_contact["phone"]
           and contact["address"] == new_contact["address"]
           and contact["description"] == new_contact["description"]
    ]
    # assert len(contactsMatching)>0
    # поскольку мы используем уникальный unique_email, логичнее проверить, что найден ровно один контакт
    assert len(contactsMatching) == 1

@pytest.mark.parametrize(
    "field,bad_field", [
        pytest.param("name", "", id="is_empty_name"),
        pytest.param("lastName", "", id="is_empty_lastName"),
        pytest.param("address", "", id="is_empty_address"),
        pytest.param("phone", "12345", id="phone_is_too_short"),
        pytest.param("phone", "123451234512345123", id="phone_is_too_long"),
        pytest.param("phone", "123456Hg", id="letters_phone"),
        pytest.param("phone", "  123 +  ", id="phone_with_spaces"),
        pytest.param("email", "testgmail.com", id="email_without @"),

    ]
)
def test_update_contact_with_bad_field(auth_headers, created_contact, field, bad_field):
    created_contact[field] = bad_field
    response = requests.put(f"{API_BASE_URL}/v1/contacts", json=created_contact, headers=auth_headers)
    assert response.status_code == 400
    assert field in response.json()["message"]

def test_delete_contact_success(auth_headers,created_contact):
    delete_response = requests.delete(f"{API_BASE_URL}/v1/contacts/{created_contact['id']}", headers=auth_headers)
    assert delete_response.status_code == 200

    list_contacts = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    contact_ids = [c["id"] for c in list_contacts.json()["contacts"]]
    # contact_ids = []
    # for c in list_contacts.json()["contacts"]:
    #     contact_ids.append(c["id"])
    assert created_contact["id"] not in contact_ids

def test_delete_contact(auth_headers):
    delete_response = requests.delete(f"{API_BASE_URL}/v1/contacts/{uuid.uuid4()}", headers=auth_headers)
    assert delete_response.status_code == 400
    assert "not found" in delete_response.json()["message"]


    # def test_add_contact(auth_headers):
    #     new_contact = {
    #         "name": "Kristina",
    #         "lastName": "Tomash",
    #         "email": "test123432@gm.com",
    #         "phone": "0557736277",
    #         "address": "Haifa",
    #         "description": "QA"
    #     }
    #
    #     response = requests.post(
    #         f"{API_BASE_URL}/v1/contacts",
    #         json=new_contact,
    #         headers=auth_headers
    #     )
    #
    #     assert response.status_code == 200
    #
    #     body = response.json()
    #     assert 'message' in body
    #     assert 'Contact was added!' in body['message']
    #
    #     new_contact['id'] = body['message'][23:]
    #     response = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    #     contacts = response.json()['contacts']
    #
    #     assert new_contact in contacts


##########################

def test_add_contact_without_token():

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test_negative@gmail.com",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact
    )

    assert response.status_code == 403  # сервер запрещает Forbidden добавление контакта без авторизации

def test_add_contact_without_name(auth_headers):   # обязательное поле в контакте

    new_contact = {
        # "name": "Kristina",  # намеренно убираем
        "lastName": "Tomash",
        "email": "test_negative@gmail.com",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["name"] == "must not be blank"
    assert body["path"] == "/v1/contacts"


def test_add_contact_without_last_name(auth_headers):   # обязательное поле в контакте

    new_contact = {
        "name": "Kristina",
        # "lastName": "Tomash",  # намеренно убираем
        "email": "test_negative@gmail.com",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["lastName"] == "must not be blank"


def test_add_contact_without_email(auth_headers):  # необязательное поле в контакте

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 200

    body = response.json()
    assert "Contact was added!" in body["message"]


def test_add_contact_without_phone(auth_headers):   # необязательное поле в контакте

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test_negative@gmail.com",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 200

    body = response.json()
    assert "Contact was added!" in body["message"]


def test_add_contact_without_address(auth_headers):   # обязательное поле в контакте

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test_negative@gmail.com",
        "phone": "0534343434",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["address"] == "must not be blank"
    assert body["path"] == "/v1/contacts"


def test_add_contact_without_description(auth_headers): # необязательное поле в контакте

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test_negative@gmail.com",
        "phone": "0534343434",
        "address": "street,123"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 200

    body = response.json()
    assert "Contact was added!" in body["message"]

    def test_add_contact_invalid_email(auth_headers):
        new_contact = {
            "name": "Kristina",
            "lastName": "Tomash",
            "email": "wrong-email",
            "phone": "0534343434",
            "address": "street,123",
            "description": "QA"
        }

        response = requests.post(
            f"{API_BASE_URL}/v1/contacts",
            json=new_contact,
            headers=auth_headers
        )

        print("INVALID EMAIL - STATUS:", response.status_code)
        print("INVALID EMAIL - BODY:", response.text)

def test_add_contact_invalid_phone(auth_headers):

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test_phone@gmail.com",
        "phone": "abc123",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["phone"] == (
        "Phone number must contain only digits! And length min 10, max 15!"
    )

def test_add_contact_invalid_email(auth_headers):

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "wrong-email",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["email"] == "must be a well-formed email address"

def test_add_contact_empty_name(auth_headers):

    new_contact = {
        "name": "",
        "lastName": "Tomash",
        "email": "test_empty_name@gmail.com",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["name"] == "must not be blank"

def test_add_contact_empty_last_name(auth_headers):

    new_contact = {
        "name": "Kristina",
        "lastName": "",
        "email": "test_empty_lastname@gmail.com",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["lastName"] == "must not be blank"


def test_add_contact_empty_address(auth_headers):

    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test_empty_address@gmail.com",
        "phone": "0534343434",
        "address": "",
        "description": "QA"
    }

    response = requests.post(
        f"{API_BASE_URL}/v1/contacts",
        json=new_contact,
        headers=auth_headers
    )

    assert response.status_code == 400

    body = response.json()

    assert body["status"] == 400
    assert body["error"] == "Bad Request"
    assert body["message"]["address"] == "must not be blank"


