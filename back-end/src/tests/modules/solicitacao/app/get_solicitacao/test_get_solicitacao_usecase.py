import pytest
from src.modules.solicitacao.app.get_solicitacao.get_solicitacao_usecase import GetSolicitacaoUsecase
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound

@pytest.fixture
def usecase(user_repo, solicitacao_repo):
    return GetSolicitacaoUsecase(user_repo, solicitacao_repo)

class Test_GetSolicitacaoUsecase:
    def test_aacd_gets_its_own(self, usecase):
        assert usecase(solicitacao_id=1, requester_id=123).nome_peca == "Prótese de mão"

    def test_aacd_gets_its_own_in_any_status(self, usecase):
        assert usecase(solicitacao_id=2, requester_id=123).id == 2

    def test_aacd_cannot_get_from_another_aacd(self, usecase, outra_solicitacao):
        _, solicitacao = outra_solicitacao
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=solicitacao.id, requester_id=123)

    @pytest.mark.parametrize("fornecedor_id", [456, 789])
    def test_fornecedor_gets_an_open_one(self, usecase, fornecedor_id):
        assert usecase(solicitacao_id=1, requester_id=fornecedor_id).id == 1

    def test_fornecedor_gets_the_one_it_accepted(self, usecase):
        assert usecase(solicitacao_id=2, requester_id=456).id == 2

    def test_fornecedor_cannot_get_one_accepted_by_another(self, usecase):
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=2, requester_id=789)

    def test_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(solicitacao_id=999, requester_id=123)

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            usecase(solicitacao_id=1, requester_id=999)
