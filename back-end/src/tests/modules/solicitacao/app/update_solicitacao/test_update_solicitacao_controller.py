import pytest
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_controller import UpdateSolicitacaoController
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_usecase import UpdateSolicitacaoUsecase
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.auth import auth

def make_request(body, solicitacao_id=1, requester_id=123):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(body=body, headers=headers, query_params={"solicitacao_id": solicitacao_id})

@pytest.fixture
def controller(user_repo, solicitacao_repo):
    return UpdateSolicitacaoController(UpdateSolicitacaoUsecase(user_repo, solicitacao_repo))

class Test_UpdateSolicitacaoController:
    def test_ok(self, controller):
        response = controller(make_request({"nome_peca": "Novo nome", "quantidade": 4,
                                            "prioridade": "Baixa", "descricao": "Nova"}))

        assert response.status_code == 200
        assert response.body["nome_peca"] == "Novo nome"
        assert response.body["quantidade"] == 4
        assert response.body["prioridade"] == "Baixa"
        assert response.body["descricao"] == "Nova"

    def test_partial_update(self, controller):
        response = controller(make_request({"material_requerido": "ABS"}))

        assert response.status_code == 200
        assert response.body["material_requerido"] == "ABS"
        assert response.body["nome_peca"] == "Prótese de mão"

    def test_owner_status_destinatario_and_file_cannot_be_changed(self, controller):
        response = controller(make_request({
            "quantidade": 3, "id_usuario_solicitante": 789, "id_usuario_destinatario": 456,
            "status": "Concluído", "arquivo_3d": {"nome_original": "x.stl"}}))

        assert response.status_code == 200
        assert response.body["id_usuario_solicitante"] == 123
        assert response.body["id_usuario_destinatario"] is None
        assert response.body["status"] == "Aberto"
        assert response.body["arquivo_3d"]["nome_original"] == "protese_mao.stl"

    def test_nothing_to_update(self, controller):
        assert controller(make_request({})).status_code == 400
        assert controller(make_request({"status": "Concluído"})).status_code == 400

    def test_without_token(self, controller):
        assert controller(make_request({"quantidade": 3}, requester_id=None)).status_code == 401

    def test_fornecedor_is_forbidden(self, controller):
        assert controller(make_request({"quantidade": 3}, requester_id=456)).status_code == 403

    def test_not_found(self, controller):
        assert controller(make_request({"quantidade": 3}, solicitacao_id=999)).status_code == 404

    def test_not_open_is_a_conflict(self, controller):
        assert controller(make_request({"quantidade": 3}, solicitacao_id=2)).status_code == 409

    @pytest.mark.parametrize("alteracao", [{"quantidade": 0}, {"quantidade": "abc"}, {"prioridade": "URGENTE"},
                                           {"nome_peca": "   "}, {"nome_peca": 5}, {"nome_peca": "x" * 151}])
    def test_invalid_values(self, controller, alteracao):
        assert controller(make_request(alteracao)).status_code == 400

    def test_invalid_id(self, controller):
        assert controller(make_request({"quantidade": 3}, solicitacao_id="abc")).status_code == 400
