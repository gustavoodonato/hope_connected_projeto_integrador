import pytest
from app import app
from src.shared.helpers.token_handler import TokenHandler

def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}

def corpo(nome):
    return {"marca_modelo": nome, "tecnologia": "FDM",
            "volume_impressao": {"x_mm": 220, "y_mm": 220, "z_mm": 250},
            "material_impressao": "PLA"}

@pytest.fixture
def client():
    return app.test_client()

class Test_GetAllImpressorasPresenter:
    def test_fornecedor_sees_what_he_registered(self, client):
        criada = client.post("/impressoras", json=corpo("Lista Propria"), headers=auth(456))
        assert criada.status_code == 201

        response = client.get("/impressoras", headers=auth(456))

        assert response.status_code == 200
        assert criada.get_json()["id"] in {i["id"] for i in response.get_json()["impressoras"]}
        assert all(i["id_usuario_fornecedor"] == 456 for i in response.get_json()["impressoras"])

    def test_aacd_sees_available_ones_of_a_fornecedor(self, client):
        criada = client.post("/impressoras", json=corpo("Lista AACD"), headers=auth(789))
        assert criada.status_code == 201

        response = client.get("/impressoras?fornecedor_id=789", headers=auth(123))

        assert response.status_code == 200
        assert criada.get_json()["id"] in {i["id"] for i in response.get_json()["impressoras"]}
        assert all(i["id_usuario_fornecedor"] == 789 for i in response.get_json()["impressoras"])
        assert all(i["status_disponibilidade"] == "Disponível" for i in response.get_json()["impressoras"])

    def test_without_token(self, client):
        assert client.get("/impressoras").status_code == 401

    def test_invalid_fornecedor_id(self, client):
        assert client.get("/impressoras?fornecedor_id=abc", headers=auth(123)).status_code == 400

    def test_login_token_works_on_the_list(self, client):
        login = client.post("/login", json={"email": "luquinhas24@gmail.com", "senha": "senha123"})
        assert login.status_code == 200

        response = client.get("/impressoras",
                              headers={"Authorization": f"Bearer {login.get_json()['token']}"})

        assert response.status_code == 200