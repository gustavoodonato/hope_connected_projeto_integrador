import pytest
from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_controller import DeleteSolicitacaoController
from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_usecase import DeleteSolicitacaoUsecase
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.auth import auth

def make_request(solicitacao_id=1, requester_id=123):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(headers=headers, query_params={"solicitacao_id": solicitacao_id})

@pytest.fixture
def controller(user_repo, solicitacao_repo, arquivo_storage):
    return DeleteSolicitacaoController(DeleteSolicitacaoUsecase(user_repo, solicitacao_repo, arquivo_storage))

class Test_DeleteSolicitacaoController:
    def test_ok(self, controller, solicitacao_repo):
        response = controller(make_request())

        assert response.status_code == 200
        assert response.body["id"] == 1
        assert response.body["message"] == "Solicitação removida com sucesso"
        assert [s.id for s in solicitacao_repo.solicitacoes] == [2, 3]

    def test_without_token(self, controller):
        assert controller(make_request(requester_id=None)).status_code == 401

    def test_fornecedor_is_forbidden(self, controller):
        assert controller(make_request(requester_id=456)).status_code == 403

    def test_not_found(self, controller):
        assert controller(make_request(solicitacao_id=999)).status_code == 404

    def test_not_open_is_a_conflict(self, controller):
        assert controller(make_request(solicitacao_id=2)).status_code == 409

    def test_invalid_id(self, controller):
        assert controller(make_request(solicitacao_id="abc")).status_code == 400
