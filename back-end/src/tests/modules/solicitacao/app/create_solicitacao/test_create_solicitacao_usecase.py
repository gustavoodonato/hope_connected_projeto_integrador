import pytest
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_usecase import CreateSolicitacaoUsecase
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock


@pytest.fixture
def usecase(user_repo, solicitacao_repo, arquivo_storage):
    return CreateSolicitacaoUsecase(user_repo, solicitacao_repo, arquivo_storage)


def criar(usecase, requester_id=123, **alteracoes):
    dados = dict(requester_id=requester_id, nome_peca="Prótese de mão", material_requerido="PLA",
                 nome_arquivo="protese.stl", conteudo_arquivo=b"solid protese")
    dados.update(alteracoes)
    return usecase(**dados)


class Test_CreateSolicitacaoUsecase:
    def test_aacd_creates(self, usecase):
        solicitacao = criar(usecase)

        assert solicitacao.id == 4
        assert solicitacao.id_usuario_solicitante == 123
        assert solicitacao.id_usuario_destinatario is None
        assert solicitacao.status == StatusSolicitacaoEnum.ABERTO
        assert solicitacao.quantidade == 1
        assert solicitacao.prioridade == PrioridadeSolicitacaoEnum.MEDIA
        assert solicitacao.arquivo_3d.nome_original == "protese.stl"
        assert solicitacao.arquivo_3d.extensao == ".stl"
        assert solicitacao.arquivo_3d.tamanho_bytes == len(b"solid protese")

    def test_is_saved(self, usecase, solicitacao_repo):
        solicitacao = criar(usecase)
        assert solicitacao_repo.get_solicitacao(solicitacao.id).nome_peca == "Prótese de mão"

    def test_file_is_stored_under_the_generated_key(self, usecase, arquivo_storage):
        solicitacao = criar(usecase)
        chave = solicitacao.arquivo_3d.chave_armazenamento

        assert chave.startswith("solicitacoes/123/") and chave.endswith(".stl")
        assert arquivo_storage.obter(chave) == b"solid protese"

    def test_key_does_not_use_the_original_name(self, usecase):
        chave = criar(usecase, nome_arquivo="segredo da AACD.stl").arquivo_3d.chave_armazenamento
        assert "segredo" not in chave

    def test_optional_fields(self, usecase):
        solicitacao = criar(usecase, quantidade=5, prioridade=PrioridadeSolicitacaoEnum.ALTA,
                            descricao="Uso diário")

        assert solicitacao.quantidade == 5
        assert solicitacao.prioridade == PrioridadeSolicitacaoEnum.ALTA
        assert solicitacao.descricao == "Uso diário"

    def test_text_is_trimmed(self, usecase):
        solicitacao = criar(usecase, nome_peca="  Órtese  ", material_requerido="  PETG ")
        assert solicitacao.nome_peca == "Órtese"
        assert solicitacao.material_requerido == "PETG"

    def test_extension_is_case_insensitive(self, usecase):
        assert criar(usecase, nome_arquivo="PROTESE.STL").arquivo_3d.extensao == ".stl"

    def test_path_in_filename_is_dropped(self, usecase):
        assert criar(usecase, nome_arquivo="../../etc/protese.stl").arquivo_3d.nome_original == "protese.stl"
        assert criar(usecase, nome_arquivo="C:\\pasta\\protese.stl").arquivo_3d.nome_original == "protese.stl"

    def test_fornecedor_is_forbidden(self, usecase, solicitacao_repo, arquivo_storage):
        with pytest.raises(ForbiddenAction):
            criar(usecase, requester_id=456)
        assert len(solicitacao_repo.solicitacoes) == 3
        assert arquivo_storage.arquivos == {}

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            criar(usecase, requester_id=999)

    @pytest.mark.parametrize("nome_arquivo", ["virus.exe", "sem_extensao", "documento.pdf", ".stl.txt"])
    def test_invalid_extension_saves_nothing(self, usecase, solicitacao_repo, arquivo_storage, nome_arquivo):
        with pytest.raises(EntityError):
            criar(usecase, nome_arquivo=nome_arquivo)
        assert len(solicitacao_repo.solicitacoes) == 3
        assert arquivo_storage.arquivos == {}

    def test_empty_file_saves_nothing(self, usecase, arquivo_storage):
        with pytest.raises(EntityError):
            criar(usecase, conteudo_arquivo=b"")
        assert arquivo_storage.arquivos == {}

    @pytest.mark.parametrize("campo, valor", [("nome_peca", "   "), ("nome_peca", "x" * 151),
                                               ("material_requerido", "  "), ("quantidade", 0),
                                               ("descricao", "x" * 1001)])
    def test_invalid_fields_save_nothing(self, usecase, solicitacao_repo, arquivo_storage, campo, valor):
        with pytest.raises(EntityError):
            criar(usecase, **{campo: valor})
        assert len(solicitacao_repo.solicitacoes) == 3
        assert arquivo_storage.arquivos == {}

    def test_file_is_removed_if_the_repository_fails(self, user_repo, arquivo_storage):
        class RepoQuebrado(SolicitacaoRepositoryMock):
            def create_solicitacao(self, new_solicitacao):
                raise RuntimeError("banco fora do ar")

        usecase = CreateSolicitacaoUsecase(user_repo, RepoQuebrado(), arquivo_storage)

        with pytest.raises(RuntimeError):
            criar(usecase)
        assert arquivo_storage.arquivos == {}
