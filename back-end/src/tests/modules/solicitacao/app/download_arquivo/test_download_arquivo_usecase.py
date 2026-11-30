import pytest
from src.modules.solicitacao.app.download_arquivo.download_arquivo_usecase import DownloadArquivoUsecase
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


@pytest.fixture
def usecase(user_repo, solicitacao_repo, arquivo_storage):
    for solicitacao in solicitacao_repo.solicitacoes:
        arquivo_storage.salvar(solicitacao.arquivo_3d.chave_armazenamento,
                               f"conteudo {solicitacao.id}".encode())
    return DownloadArquivoUsecase(user_repo, solicitacao_repo, arquivo_storage)


class Test_DownloadArquivoUsecase:
    def test_owner_downloads(self, usecase):
        arquivo, conteudo = usecase(solicitacao_id=1, requester_id=123)

        assert arquivo.nome_original == "protese_mao.stl"
        assert conteudo == b"conteudo 1"

    @pytest.mark.parametrize("fornecedor_id", [456, 789])
    def test_fornecedor_downloads_an_open_one(self, usecase, fornecedor_id):
        assert usecase(solicitacao_id=1, requester_id=fornecedor_id)[1] == b"conteudo 1"

    def test_fornecedor_downloads_the_one_it_accepted(self, usecase):
        assert usecase(solicitacao_id=2, requester_id=456)[1] == b"conteudo 2"

    def test_fornecedor_cannot_download_one_accepted_by_another(self, usecase):
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=2, requester_id=789)

    def test_aacd_cannot_download_from_another_aacd(self, usecase, outra_solicitacao):
        _, solicitacao = outra_solicitacao
        with pytest.raises(ForbiddenAction):
            usecase(solicitacao_id=solicitacao.id, requester_id=123)

    def test_solicitacao_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(solicitacao_id=999, requester_id=123)

    def test_file_missing_in_the_storage(self, user_repo, solicitacao_repo, arquivo_storage):
        usecase = DownloadArquivoUsecase(user_repo, solicitacao_repo, arquivo_storage)
        with pytest.raises(NoItemsFound):
            usecase(solicitacao_id=1, requester_id=123)

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            usecase(solicitacao_id=1, requester_id=999)
