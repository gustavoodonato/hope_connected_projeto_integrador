from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.domain.repositories.arquivo_storage_interface import IArquivoStorage
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import InvalidTransition
from src.shared.helpers.solicitcao_acess import buscar_solicitacao_do_dono

class DeleteSolicitacaoUsecase:
    def __init__(self, user_repo: IUserRepository, solicitacao_repo: ISolicitacaoRepository,
                 arquivo_storage: IArquivoStorage):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo
        self.arquivo_storage = arquivo_storage

    def __call__(self, solicitacao_id: int, requester_id: int) -> Solicitacao:
        solicitacao = buscar_solicitacao_do_dono(
            self.user_repo, self.solicitacao_repo, solicitacao_id, requester_id,
            "apagar solicitação de outro usuário")

        if solicitacao.status != StatusSolicitacaoEnum.ABERTO:
            raise InvalidTransition("só solicitações abertas podem ser apagadas")

        removida = self.solicitacao_repo.delete_solicitacao(solicitacao.id)
        # o arquivo só é apagado depois que o registro saiu do repositório
        self.arquivo_storage.deletar(removida.arquivo_3d.chave_armazenamento)
        return removida
