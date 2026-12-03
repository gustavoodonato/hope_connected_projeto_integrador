import pytest

from app import app
from src.shared.helpers.token_handler import TokenHandler


def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}


CORPO = {"marca_modelo": "Alterar Esta", "tecnologia": "FDM",
         "volume_impressao": {"x_mm": 220, "y_mm": 220, "z_mm": 250},
            "material_impressao": "PLA"}


@pytest.fixture
def client():
    return app.test_client()


def criar(client, fornecedor_id=456):
    resposta = client.post("/impressoras", json=CORPO, headers=auth(fornecedor_id))
    assert resposta.status_code == 201
    return resposta.get_json()["id"]


class Test_UpdateImpressoraPresenter:
    def test_patch_changes_the_name_and_get_sees_it(self, client):
        uid = criar(client)

        response = client.patch(f"/impressoras/{uid}", json={"marca_modelo": "Nome Novo"}, headers=auth(456))

        assert response.status_code == 200
        assert response.get_json()["marca_modelo"] == "Nome Novo"
        assert client.get(f"/impressoras/{uid}", headers=auth(456)).get_json()["marca_modelo"] == "Nome Novo"

    def test_put_also_works(self, client):
        uid = criar(client)
        response = client.put(f"/impressoras/{uid}", json={"marca_modelo": "Via Put"}, headers=auth(456))
        assert response.status_code == 200

    def test_switch_off_and_on(self, client):
        uid = criar(client)

        off = client.patch(f"/impressoras/{uid}", json={"status_disponibilidade": "Inativa"}, headers=auth(456))
        on = client.patch(f"/impressoras/{uid}", json={"status_disponibilidade": "Disponível"}, headers=auth(456))

        assert off.get_json()["status_disponibilidade"] == "Inativa"
        assert on.get_json()["status_disponibilidade"] == "Disponível"

    def test_another_fornecedor_is_forbidden(self, client):
        uid = criar(client, fornecedor_id=456)

        response = client.patch(f"/impressoras/{uid}", json={"marca_modelo": "Invasor"}, headers=auth(789))

        assert response.status_code == 403
        assert client.get(f"/impressoras/{uid}", headers=auth(456)).get_json()["marca_modelo"] == "Alterar Esta"

    def test_not_found(self, client):
        response = client.patch("/impressoras/99999", json={"marca_modelo": "X"}, headers=auth(456))
        assert response.status_code == 404

    def test_without_body(self, client):
        uid = criar(client)
        assert client.patch(f"/impressoras/{uid}", headers=auth(456)).status_code == 400

    def test_without_token(self, client):
        uid = criar(client)
        assert client.patch(f"/impressoras/{uid}", json={"marca_modelo": "X"}).status_code == 401