import pytest
from app import app
from src.shared.helpers.token_handler import TokenHandler

def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}

CORPO = {"marca_modelo": "Ver Uma", "tecnologia": "FDM",
         "volume_impressao": {"x_mm": 220, "y_mm": 220, "z_mm": 250},
            "material_impressao": "PLA"}

@pytest.fixture
def client():
    return app.test_client()

def criar(client, fornecedor_id=456):
    resposta = client.post("/impressoras", json=CORPO, headers=auth(fornecedor_id))
    assert resposta.status_code == 201
    return resposta.get_json()["id"]

class Test_GetImpressoraPresenter:
    def test_dono_gets_it(self, client):
        uid = criar(client)
        response = client.get(f"/impressoras/{uid}", headers=auth(456))
        assert response.status_code == 200
        assert response.get_json()["marca_modelo"] == "Ver Uma"

    def test_aacd_gets_an_available_one(self, client):
        uid = criar(client)
        assert client.get(f"/impressoras/{uid}", headers=auth(123)).status_code == 200

    def test_another_fornecedor_is_forbidden(self, client):
        uid = criar(client, fornecedor_id=456)
        assert client.get(f"/impressoras/{uid}", headers=auth(789)).status_code == 403

    def test_not_found(self, client):
        assert client.get("/impressoras/99999", headers=auth(456)).status_code == 404

    def test_non_numeric_id(self, client):
        assert client.get("/impressoras/abc", headers=auth(456)).status_code == 400

    def test_without_token(self, client):
        uid = criar(client)
        assert client.get(f"/impressoras/{uid}").status_code == 401