from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.solicitcao_acess import buscar_solicitacao_visivel

class GetSolicitacaoUsecase:
    def __init__(self, user_repo: IUserRepository, solicitacao_repo: ISolicitacaoRepository):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo

    def __call__(self, solicitacao_id: int, requester_id: int) -> Solicitacao:
        return buscar_solicitacao_visivel(
            self.user_repo, self.solicitacao_repo, solicitacao_id, requester_id,
            "ver solicitação de outro usuário")
