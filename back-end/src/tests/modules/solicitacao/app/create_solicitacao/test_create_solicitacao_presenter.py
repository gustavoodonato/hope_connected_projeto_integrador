import io
import pytest
from app import app
from src.shared.helpers.auth import auth


def form(**alteracoes):
    dados = {"nome_peca": "Prótese teste", "material_requerido": "PLA",
             "arquivo_3d": (io.BytesIO(b"solid teste"), "protese.stl")}
    dados.update(alteracoes)
    return {k: v for k, v in dados.items() if v is not None}


@pytest.fixture
def client():
    return app.test_client()


class Test_CreateSolicitacaoPresenter:
    def test_aacd_creates(self, client):
        response = client.post("/solicitacoes", data=form(), headers=auth(123),
                               content_type="multipart/form-data")

        assert response.status_code == 201
        assert response.get_json()["id_usuario_solicitante"] == 123
        assert response.get_json()["arquivo_3d"]["tamanho_bytes"] == len(b"solid teste")
        assert "chave_armazenamento" not in response.get_json()["arquivo_3d"]

    def test_accepts_accented_filename(self, client):
        response = client.post("/solicitacoes", data=form(arquivo_3d=(io.BytesIO(b"x"), "órtese.stl")),
                               headers=auth(123), content_type="multipart/form-data")

        assert response.status_code == 201
        assert response.get_json()["arquivo_3d"]["nome_original"] == "órtese.stl"

    def test_fornecedor_is_forbidden(self, client):
        assert client.post("/solicitacoes", data=form(), headers=auth(456),
                           content_type="multipart/form-data").status_code == 403

    def test_without_token(self, client):
        assert client.post("/solicitacoes", data=form(), content_type="multipart/form-data").status_code == 401

    def test_without_file(self, client):
        response = client.post("/solicitacoes", data=form(arquivo_3d=None), headers=auth(123),
                               content_type="multipart/form-data")
        assert response.status_code == 400

    def test_json_body_has_no_file(self, client):
        response = client.post("/solicitacoes", json={"nome_peca": "x", "material_requerido": "PLA"},
                               headers=auth(123))
        assert response.status_code == 400

    def test_invalid_extension(self, client):
        response = client.post("/solicitacoes", data=form(arquivo_3d=(io.BytesIO(b"x"), "a.exe")),
                               headers=auth(123), content_type="multipart/form-data")
        assert response.status_code == 400

    def test_methods_not_allowed(self, client):
        assert client.put("/solicitacoes", headers=auth(123)).status_code == 405
        assert client.delete("/solicitacoes", headers=auth(123)).status_code == 405
