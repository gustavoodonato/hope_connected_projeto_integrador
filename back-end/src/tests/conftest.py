import pytest
from src.shared.domain.entities.arquivo3d import Arquivo3D
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.entities.user import User
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.infra.repositories.arquivo_storage_repository_mock import ArquivoStorageRepositoryMock
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock

@pytest.fixture
def user_repo():
    return UserRepositoryMock()

@pytest.fixture
def solicitacao_repo():
    return SolicitacaoRepositoryMock()

@pytest.fixture
def arquivo_storage():
    return ArquivoStorageRepositoryMock()

@pytest.fixture
def outra_solicitacao(user_repo, solicitacao_repo, arquivo_storage):
    """Uma solicitação aberta de OUTRO usuário AACD (com arquivo no storage).
    Devolve (id_outro_aacd, solicitacao)."""
    outro = user_repo.create_user(User(nome="Outra AACD", email="outra@aacd.org",
                                       senha_hash="x", role=RoleEnum.AACD))
    chave = f"solicitacoes/{outro.id}/outra.stl"
    arquivo_storage.salvar(chave, b"outro arquivo")
    solicitacao = solicitacao_repo.create_solicitacao(Solicitacao(
        id_usuario_solicitante=outro.id, nome_peca="Peça de outra AACD", material_requerido="PLA",
        arquivo_3d=Arquivo3D(nome_original="outra.stl", chave_armazenamento=chave,
                             extensao="stl", tamanho_bytes=13)))
    return outro.id, solicitacao