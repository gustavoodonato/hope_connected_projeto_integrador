import pytest
from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_controller import GetAllSolicitacoesController
from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_usecase import GetAllSolicitacoesUsecase
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.auth import auth

def make_request(requester_id=123, **query):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(headers=headers, query_params=query)

@pytest.fixture
def controller(user_repo, solicitacao_repo):
    return GetAllSolicitacoesController(GetAllSolicitacoesUsecase(user_repo, solicitacao_repo))

class Test_GetAllSolicitacoesController:
    def test_aacd(self, controller):
        response = controller(make_request())

        assert response.status_code == 200
        assert response.body["total"] == 3
        assert [s["id"] for s in response.body["solicitacoes"]] == [3, 2, 1]

    def test_fornecedor_default_is_abertas(self, controller):
        assert [s["id"] for s in controller(make_request(456)).body["solicitacoes"]] == [3, 1]

    def test_fornecedor_aceitas(self, controller):
        response = controller(make_request(456, escopo="aceitas"))
        assert [s["id"] for s in response.body["solicitacoes"]] == [2]

    def test_invalid_escopo(self, controller):
        assert controller(make_request(456, escopo="todas")).status_code == 400

    def test_without_token(self, controller):
        assert controller(make_request(None)).status_code == 401

    def test_unknown_user_in_token(self, controller):
        assert controller(make_request(999)).status_code == 401
