from typing import List, Optional
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction
from src.shared.helpers.solicitcao_acess import buscar_requester

ESCOPO_ABERTAS = "abertas"
ESCOPO_ACEITAS = "aceitas"


class GetAllSolicitacoesUsecase:
    def __init__(self, user_repo: IUserRepository, solicitacao_repo: ISolicitacaoRepository):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo

    def __call__(self, requester_id: int, escopo: Optional[str] = None) -> List[Solicitacao]:
        requester = buscar_requester(self.user_repo, requester_id)

        if requester.role == RoleEnum.AACD:
            # a AACD só enxerga as suas, qualquer que seja o escopo enviado
            solicitacoes = self.solicitacao_repo.get_solicitacoes_by_solicitante(requester.id)

        elif requester.role == RoleEnum.FORNECEDOR:
            escopo = escopo or ESCOPO_ABERTAS
            if escopo == ESCOPO_ABERTAS:
                solicitacoes = self.solicitacao_repo.get_solicitacoes_abertas()
            elif escopo == ESCOPO_ACEITAS:
                solicitacoes = self.solicitacao_repo.get_solicitacoes_by_destinatario(requester.id)
            else:
                raise EntityError("escopo")

        else:
            raise ForbiddenAction("listar solicitações")

        return sorted(solicitacoes, key=lambda s: s.data_criacao, reverse=True)
