import pytest
from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_usecase import GetAllSolicitacoesUsecase
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import InvalidToken

@pytest.fixture
def usecase(user_repo, solicitacao_repo):
    return GetAllSolicitacoesUsecase(user_repo, solicitacao_repo)

def ids(solicitacoes):
    return [s.id for s in solicitacoes]

class Test_GetAllSolicitacoesUsecase:
    def test_aacd_gets_only_its_own_newest_first(self, usecase):
        assert ids(usecase(requester_id=123)) == [3, 2, 1]

    def test_aacd_does_not_see_others(self, usecase, outra_solicitacao):
        assert ids(usecase(requester_id=123)) == [3, 2, 1]

    def test_aacd_ignores_the_escopo(self, usecase):
        assert ids(usecase(requester_id=123, escopo="aceitas")) == [3, 2, 1]

    def test_fornecedor_gets_the_open_ones_by_default(self, usecase):
        assert ids(usecase(requester_id=456)) == [3, 1]

    def test_fornecedor_escopo_abertas(self, usecase):
        assert ids(usecase(requester_id=789, escopo="abertas")) == [3, 1]

    def test_fornecedor_escopo_aceitas(self, usecase):
        assert ids(usecase(requester_id=456, escopo="aceitas")) == [2]

    def test_fornecedor_without_aceitas(self, usecase):
        assert usecase(requester_id=789, escopo="aceitas") == []

    def test_open_ones_include_other_aacd_users(self, usecase, outra_solicitacao):
        _, solicitacao = outra_solicitacao
        assert solicitacao.id in ids(usecase(requester_id=456))

    def test_invalid_escopo(self, usecase):
        with pytest.raises(EntityError):
            usecase(requester_id=456, escopo="todas")

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            usecase(requester_id=999)
