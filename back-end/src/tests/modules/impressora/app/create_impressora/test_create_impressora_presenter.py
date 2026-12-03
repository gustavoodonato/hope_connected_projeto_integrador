import pytest

from app import app
from src.shared.helpers.token_handler import TokenHandler

def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}

CORPO = {"marca_modelo": "Prusa MK4", "tecnologia": "FDM",
         "volume_impressao": {"x_mm": 250, "y_mm": 210, "z_mm": 220},
            "material_impressao": "PLA"}

@pytest.fixture
def client():
    return app.test_client()

class Test_CreateImpressoraPresenter:
    def test_fornecedor_creates(self, client):
        response = client.post("/impressoras", json=CORPO, headers=auth(456))

        assert response.status_code == 201
        assert response.get_json()["id_usuario_fornecedor"] == 456
        assert response.get_json()["marca_modelo"] == "Prusa MK4"

    def test_aacd_is_forbidden(self, client):
        assert client.post("/impressoras", json=CORPO, headers=auth(123)).status_code == 403

    def test_without_token(self, client):
        assert client.post("/impressoras", json=CORPO).status_code == 401

    def test_without_body(self, client):
        assert client.post("/impressoras", headers=auth(456)).status_code == 400

    def test_invalid_volume(self, client):
        corpo = {**CORPO, "volume_impressao": {"x_mm": 0, "y_mm": 1, "z_mm": 1}}
        assert client.post("/impressoras", json=corpo, headers=auth(456)).status_code == 400

    def test_methods_not_allowed(self, client):
        assert client.put("/impressoras", headers=auth(456)).status_code == 405
        assert client.delete("/impressoras", headers=auth(456)).status_code == 405