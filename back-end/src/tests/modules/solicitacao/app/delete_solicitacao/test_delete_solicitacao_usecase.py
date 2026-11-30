import pytest
from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_usecase import DeleteSolicitacaoUsecase
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound

@pytest.fixture
def usecase(user_repo, solicitacao_repo, arquivo_storage):
    return DeleteSolicitacaoUsecase(user_repo, solicitacao_repo, arquivo_storage)

class Test_DeleteSolicitacaoUsecase:
    def test_owner_deletes(self, usecase, solicitacao_repo):
        removida = usecase(solicitacao_id=1, requester_id=123)

        assert removida.id == 1
        with pytest.raises(NoItemsFound):
            solicitacao_repo.get_solicitacao(1)

    def test_file_is_deleted_too(self, usecase, arquivo_storage, solicitacao_repo):
        chave = solicitacao_repo.get_solicitacao(1).arquivo_3d.chave_armazenamento
        arquivo_storage.salvar(chave, b"conteudo")

        usecase(solicitacao_id=1, requester_id=123)

        assert not arquivo_storage.existe(chave)

    def test_works_when_the_file_is_already_gone(self, usecase):
        assert usecase(solicitacao_id=1, requester_id=123).id == 1

    def test_other_files_are_kept(self, usecase, arquivo_storage, solicitacao_repo):
        chave_outra = solicitacao_repo.get_solicitacao(3).arquivo_3d.chave_armazenamento
        arquivo_storage.salvar(chave_outra, b"outra")

        usecase(solicitacao_id=1, requester_id=123)

        assert arquivo_storage.existe(chave_outra)

    def test_fornecedor_is_forbidden(self, usecase, solicitacao_repo):
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=1, requester_id=456)
        assert solicitacao_repo.get_solicitacao(1).id == 1

    def test_aacd_cannot_delete_from_another_aacd(self, usecase, outra_solicitacao, arquivo_storage):
        _, solicitacao = outra_solicitacao
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=solicitacao.id, requester_id=123)
        assert arquivo_storage.existe(solicitacao.arquivo_3d.chave_armazenamento)

    def test_only_open_ones_can_be_deleted(self, usecase, solicitacao_repo):
        with pytest.raises(InvalidTransition):
            usecase(solicitacao_id=2, requester_id=123)
        assert solicitacao_repo.get_solicitacao(2).id == 2

    def test_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(solicitacao_id=999, requester_id=123)

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            usecase(solicitacao_id=1, requester_id=999)
