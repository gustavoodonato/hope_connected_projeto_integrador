from typing import Tuple
from src.shared.domain.entities.arquivo3d import Arquivo3D
from src.shared.domain.repositories.arquivo_storage_interface import IArquivoStorage
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.solicitcao_acess import buscar_solicitacao_visivel

class DownloadArquivoUsecase:
    def __init__(self, user_repo: IUserRepository, solicitacao_repo: ISolicitacaoRepository,
                 arquivo_storage: IArquivoStorage):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo
        self.arquivo_storage = arquivo_storage

    def __call__(self, solicitacao_id: int, requester_id: int) -> Tuple[Arquivo3D, bytes]:
        solicitacao = buscar_solicitacao_visivel(
            self.user_repo, self.solicitacao_repo, solicitacao_id, requester_id,
            "baixar arquivo de solicitação de outro usuário")

        arquivo = solicitacao.arquivo_3d
        return arquivo, self.arquivo_storage.obter(arquivo.chave_armazenamento)
