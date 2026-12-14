import requests

from config import API_BASE_URL
from example import response


def test_get_contacts_without_token():
    response = requests.get(f"{API_BASE_URL}/v1/contacts")
    assert response.status_code == 403

def test_get_contacts_with_token_success(auth_headers):
    response = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    assert response.status_code == 200

    body = response.json()
    assert  "contacts" in body
    assert isinstance(body["contacts"], list)

def test_add_contact(auth_headers):
    new_contact = {
        "name": "Kristina",
        "lastName": "Tomash",
        "email": "test123@gmail.com",
        "phone": "0534343434",
        "address": "street,123",
        "description": "QA"

    }
    response = requests.post(f"{API_BASE_URL}/v1/contacts", json=new_contact,headers=auth_headers)
    assert response.status_code == 200
    assert "Contact" in response.json()["message"]


    list_contacts = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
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
    assert len(contactsMatching)>0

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