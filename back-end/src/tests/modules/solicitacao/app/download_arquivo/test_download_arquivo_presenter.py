import io
import pytest
from app import app
from src.shared.helpers.auth import auth


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def solicitacao_id(client):
    response = client.post("/solicitacoes", headers=auth(123), content_type="multipart/form-data",
                           data={"nome_peca": "Peça para baixar", "material_requerido": "PLA",
                                 "arquivo_3d": (io.BytesIO(b"solid conteudo"), "minha prótese.stl")})
    return response.get_json()["id"]


class Test_DownloadArquivoPresenter:
    def test_owner_downloads_the_same_bytes(self, client, solicitacao_id):
        response = client.get(f"/solicitacoes/{solicitacao_id}/arquivo", headers=auth(123))

        assert response.status_code == 200
        assert response.data == b"solid conteudo"
        assert response.headers["Content-Type"] == "application/octet-stream"
        assert response.headers["Content-Disposition"].startswith("attachment")
        assert "stl" in response.headers["Content-Disposition"]

    def test_fornecedor_downloads_an_open_one(self, client, solicitacao_id):
        response = client.get(f"/solicitacoes/{solicitacao_id}/arquivo", headers=auth(456))
        assert response.status_code == 200 and response.data == b"solid conteudo"

    def test_fornecedor_cannot_download_one_accepted_by_another(self, client):
        assert client.get("/solicitacoes/2/arquivo", headers=auth(789)).status_code == 403

    def test_without_token(self, client, solicitacao_id):
        assert client.get(f"/solicitacoes/{solicitacao_id}/arquivo").status_code == 401

    def test_not_found(self, client):
        assert client.get("/solicitacoes/999/arquivo", headers=auth(123)).status_code == 404

    def test_error_response_is_json(self, client):
        response = client.get("/solicitacoes/999/arquivo", headers=auth(123))
        assert response.is_json
