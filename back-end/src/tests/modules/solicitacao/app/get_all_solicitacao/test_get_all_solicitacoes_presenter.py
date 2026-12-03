import pytest
from app import app
from src.shared.helpers.auth import auth

@pytest.fixture
def client():
    return app.test_client()

class Test_GetAllSolicitacoesPresenter:
    def test_aacd_gets_its_own(self, client):
        response = client.get("/solicitacoes", headers=auth(123))

        assert response.status_code == 200
        assert response.get_json()["total"] >= 3
        assert all(s["id_usuario_solicitante"] == 123 for s in response.get_json()["solicitacoes"])

    def test_fornecedor_gets_the_open_ones(self, client):
        solicitacoes = client.get("/solicitacoes", headers=auth(456)).get_json()["solicitacoes"]
        assert solicitacoes and all(s["status"] == "Aberto" for s in solicitacoes)

    def test_fornecedor_aceitas(self, client):
        solicitacoes = client.get("/solicitacoes?escopo=aceitas", headers=auth(456)).get_json()["solicitacoes"]
        assert solicitacoes and all(s["id_usuario_destinatario"] == 456 for s in solicitacoes)

    def test_invalid_escopo(self, client):
        assert client.get("/solicitacoes?escopo=todas", headers=auth(456)).status_code == 400

    def test_without_token(self, client):
        assert client.get("/solicitacoes").status_code == 401
