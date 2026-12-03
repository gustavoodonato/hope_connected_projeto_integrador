import pytest
from src.modules.solicitacao.app.get_solicitacao.get_solicitacao_controller import GetSolicitacaoController
from src.modules.solicitacao.app.get_solicitacao.get_solicitacao_usecase import GetSolicitacaoUsecase
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.auth import auth

def make_request(solicitacao_id=1, requester_id=123):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(headers=headers, query_params={"solicitacao_id": solicitacao_id})

@pytest.fixture
def controller(user_repo, solicitacao_repo):
    return GetSolicitacaoController(GetSolicitacaoUsecase(user_repo, solicitacao_repo))

class Test_GetSolicitacaoController:
    def test_ok(self, controller):
        response = controller(make_request())

        assert response.status_code == 200
        assert response.body["id"] == 1
        assert response.body["nome_peca"] == "Prótese de mão"

    def test_id_as_string(self, controller):
        assert controller(make_request(solicitacao_id="3")).body["id"] == 3

    def test_fornecedor_gets_an_open_one(self, controller):
        assert controller(make_request(requester_id=456)).status_code == 200

    def test_fornecedor_cannot_get_one_accepted_by_another(self, controller):
        assert controller(make_request(solicitacao_id=2, requester_id=789)).status_code == 403

    def test_not_found(self, controller):
        assert controller(make_request(solicitacao_id=999)).status_code == 404

    def test_without_token(self, controller):
        assert controller(make_request(requester_id=None)).status_code == 401

    def test_unknown_user_in_token(self, controller):
        assert controller(make_request(requester_id=999)).status_code == 401

    def test_invalid_id(self, controller):
        assert controller(make_request(solicitacao_id="abc")).status_code == 400

    def test_without_id(self, controller):
        assert controller(HttpRequest(headers=auth(123))).status_code == 400
