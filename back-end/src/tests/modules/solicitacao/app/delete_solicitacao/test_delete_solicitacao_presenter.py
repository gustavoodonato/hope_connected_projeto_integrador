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
                           data={"nome_peca": "Peça para apagar", "material_requerido": "PLA",
                                 "arquivo_3d": (io.BytesIO(b"x"), "p.stl")})
    return response.get_json()["id"]

class Test_DeleteSolicitacaoPresenter:
    def test_owner_deletes(self, client, minha_solicitacao_id):
        response = client.delete(f"/solicitacoes/{minha_solicitacao_id}", headers=auth(123))

        assert response.status_code == 200
        assert client.get(f"/solicitacoes/{minha_solicitacao_id}", headers=auth(123)).status_code == 404

    def test_file_is_gone_after_delete(self, client, minha_solicitacao_id):
        client.delete(f"/solicitacoes/{minha_solicitacao_id}", headers=auth(123))
        assert client.get(f"/solicitacoes/{minha_solicitacao_id}/arquivo", headers=auth(123)).status_code == 404

    def test_fornecedor_is_forbidden(self, client, minha_solicitacao_id):
        assert client.delete(f"/solicitacoes/{minha_solicitacao_id}", headers=auth(456)).status_code == 403

    def test_without_token(self, client):
        assert client.delete("/solicitacoes/1").status_code == 401

    def test_not_found(self, client):
        assert client.delete("/solicitacoes/999", headers=auth(123)).status_code == 404

    def test_in_production_is_a_conflict(self, client):
        assert client.delete("/solicitacoes/2", headers=auth(123)).status_code == 409
