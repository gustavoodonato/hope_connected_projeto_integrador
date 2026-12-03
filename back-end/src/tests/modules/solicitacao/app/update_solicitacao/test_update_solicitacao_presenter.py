import io
import pytest
from app import app
from src.shared.helpers.auth import auth


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def minha_solicitacao_id(client):
    response = client.post("/solicitacoes", headers=auth(123), content_type="multipart/form-data",
                           data={"nome_peca": "Peça para editar", "material_requerido": "PLA",
                                 "arquivo_3d": (io.BytesIO(b"x"), "p.stl")})
    return response.get_json()["id"]


class Test_UpdateSolicitacaoPresenter:
    def test_patch(self, client, minha_solicitacao_id):
        response = client.patch(f"/solicitacoes/{minha_solicitacao_id}", json={"quantidade": 7},
                                headers=auth(123))

        assert response.status_code == 200
        assert response.get_json()["quantidade"] == 7

    def test_put(self, client, minha_solicitacao_id):
        response = client.put(f"/solicitacoes/{minha_solicitacao_id}", json={"nome_peca": "Outro nome"},
                              headers=auth(123))

        assert response.status_code == 200
        assert response.get_json()["nome_peca"] == "Outro nome"

    def test_fornecedor_is_forbidden(self, client, minha_solicitacao_id):
        response = client.patch(f"/solicitacoes/{minha_solicitacao_id}", json={"quantidade": 7},
                                headers=auth(456))
        assert response.status_code == 403

    def test_without_token(self, client):
        assert client.patch("/solicitacoes/1", json={"quantidade": 7}).status_code == 401

    def test_not_found(self, client):
        assert client.patch("/solicitacoes/999", json={"quantidade": 7}, headers=auth(123)).status_code == 404

    def test_in_production_is_a_conflict(self, client):
        assert client.patch("/solicitacoes/2", json={"quantidade": 7}, headers=auth(123)).status_code == 409

    def test_without_body(self, client):
        assert client.patch("/solicitacoes/1", headers=auth(123)).status_code == 400
