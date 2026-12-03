import pytest
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_usecase import UpdateSolicitacaoUsecase
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound

@pytest.fixture
def usecase(user_repo, solicitacao_repo):
    return UpdateSolicitacaoUsecase(user_repo, solicitacao_repo)


class Test_UpdateSolicitacaoUsecase:
    def test_owner_updates(self, usecase):
        solicitacao = usecase(solicitacao_id=1, requester_id=123, nome_peca="Prótese de antebraço",
                              material_requerido="ABS", quantidade=4,
                              prioridade=PrioridadeSolicitacaoEnum.BAIXA, descricao="Nova descrição")

        assert solicitacao.nome_peca == "Prótese de antebraço"
        assert solicitacao.material_requerido == "ABS"
        assert solicitacao.quantidade == 4
        assert solicitacao.prioridade == PrioridadeSolicitacaoEnum.BAIXA
        assert solicitacao.descricao == "Nova descrição"

    def test_keeps_what_was_not_informed(self, usecase):
        solicitacao = usecase(solicitacao_id=1, requester_id=123, quantidade=9)

        assert solicitacao.quantidade == 9
        assert solicitacao.nome_peca == "Prótese de mão"
        assert solicitacao.material_requerido == "PLA"

    def test_is_saved(self, usecase, solicitacao_repo):
        usecase(solicitacao_id=1, requester_id=123, nome_peca="  Novo nome  ")
        assert solicitacao_repo.get_solicitacao(1).nome_peca == "Novo nome"

    def test_owner_status_destinatario_and_file_do_not_change(self, usecase, solicitacao_repo):
        antes = solicitacao_repo.get_solicitacao(1)
        depois = usecase(solicitacao_id=1, requester_id=123, quantidade=3)

        assert depois.id_usuario_solicitante == antes.id_usuario_solicitante
        assert depois.status == StatusSolicitacaoEnum.ABERTO
        assert depois.id_usuario_destinatario is None
        assert depois.arquivo_3d == antes.arquivo_3d
        assert depois.data_criacao == antes.data_criacao

    def test_fornecedor_is_forbidden(self, usecase):
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=1, requester_id=456, nome_peca="Invasão")

    def test_aacd_cannot_update_from_another_aacd(self, usecase, outra_solicitacao):
        _, solicitacao = outra_solicitacao
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=solicitacao.id, requester_id=123, nome_peca="Invasão")

    def test_only_open_ones_can_be_updated(self, usecase, solicitacao_repo):
        with pytest.raises(InvalidTransition):
            usecase(solicitacao_id=2, requester_id=123, nome_peca="Tarde demais")
        assert solicitacao_repo.get_solicitacao(2).nome_peca == "Órtese de punho"

    def test_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(solicitacao_id=999, requester_id=123, nome_peca="x")

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            usecase(solicitacao_id=1, requester_id=999, nome_peca="x")

    @pytest.mark.parametrize("campo, valor", [("nome_peca", "x" * 151), ("quantidade", 0),
                                               ("material_requerido", "x" * 61), ("descricao", "x" * 1001)])
    def test_invalid_value_keeps_original(self, usecase, solicitacao_repo, campo, valor):
        with pytest.raises(EntityError):
            usecase(solicitacao_id=1, requester_id=123, **{campo: valor})
        assert solicitacao_repo.get_solicitacao(1).nome_peca == "Prótese de mão"
        assert solicitacao_repo.get_solicitacao(1).quantidade == 2
