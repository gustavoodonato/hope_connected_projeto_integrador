import pytest
from app import app
from src.shared.helpers.auth import auth

@pytest.fixture
def client():
    return app.test_client()

class Test_GetSolicitacaoPresenter:
    def test_aacd_gets_its_own(self, client):
        response = client.get("/solicitacoes/1", headers=auth(123))

        assert response.status_code == 200
        assert response.get_json()["nome_peca"] == "Prótese de mão"

    def test_fornecedor_gets_an_open_one(self, client):
        assert client.get("/solicitacoes/1", headers=auth(456)).status_code == 200

    def test_fornecedor_cannot_get_one_accepted_by_another(self, client):
        assert client.get("/solicitacoes/2", headers=auth(789)).status_code == 403

    def test_not_found(self, client):
        assert client.get("/solicitacoes/999", headers=auth(123)).status_code == 404

    def test_without_token(self, client):
        assert client.get("/solicitacoes/1").status_code == 401

    def test_invalid_id(self, client):
        assert client.get("/solicitacoes/abc", headers=auth(123)).status_code == 400
