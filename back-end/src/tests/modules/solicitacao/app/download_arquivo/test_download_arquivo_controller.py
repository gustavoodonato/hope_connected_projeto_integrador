import pytest
from src.modules.solicitacao.app.download_arquivo.download_arquivo_controller import DownloadArquivoController
from src.modules.solicitacao.app.download_arquivo.download_arquivo_usecase import DownloadArquivoUsecase
from src.shared.domain.helpers.external_interfaces.http_codes import FileResponse
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.auth import auth


def make_request(solicitacao_id=1, requester_id=123):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(headers=headers, query_params={"solicitacao_id": solicitacao_id})


@pytest.fixture
def controller(user_repo, solicitacao_repo, arquivo_storage):
    for solicitacao in solicitacao_repo.solicitacoes:
        arquivo_storage.salvar(solicitacao.arquivo_3d.chave_armazenamento, b"conteudo")
    return DownloadArquivoController(DownloadArquivoUsecase(user_repo, solicitacao_repo, arquivo_storage))


class Test_DownloadArquivoController:
    def test_ok(self, controller):
        response = controller(make_request())

        assert isinstance(response, FileResponse)
        assert response.status_code == 200
        assert response.content == b"conteudo"
        assert response.filename == "protese_mao.stl"
        assert response.content_type == "application/octet-stream"

    def test_fornecedor_downloads_an_open_one(self, controller):
        assert controller(make_request(requester_id=456)).status_code == 200

    def test_without_token(self, controller):
        assert controller(make_request(requester_id=None)).status_code == 401

    def test_fornecedor_cannot_download_one_accepted_by_another(self, controller):
        assert controller(make_request(solicitacao_id=2, requester_id=789)).status_code == 403

    def test_solicitacao_not_found(self, controller):
        assert controller(make_request(solicitacao_id=999)).status_code == 404

    def test_file_missing_in_the_storage(self, user_repo, solicitacao_repo, arquivo_storage):
        controller = DownloadArquivoController(DownloadArquivoUsecase(user_repo, solicitacao_repo, arquivo_storage))
        assert controller(make_request()).status_code == 404

    def test_invalid_id(self, controller):
        assert controller(make_request(solicitacao_id="abc")).status_code == 400
