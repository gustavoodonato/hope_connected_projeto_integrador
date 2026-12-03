from typing import Optional

from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import InvalidTransition
from src.shared.helpers.solicitcao_acess import buscar_solicitacao_do_dono

class UpdateSolicitacaoUsecase:
    def __init__(self, user_repo: IUserRepository, solicitacao_repo: ISolicitacaoRepository):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo

    def __call__(self, solicitacao_id: int, requester_id: int,
                 nome_peca: Optional[str] = None, material_requerido: Optional[str] = None,
                 quantidade: Optional[int] = None,
                 prioridade: Optional[PrioridadeSolicitacaoEnum] = None,
                 descricao: Optional[str] = None) -> Solicitacao:
        solicitacao = buscar_solicitacao_do_dono(
            self.user_repo, self.solicitacao_repo, solicitacao_id, requester_id,
            "alterar solicitação de outro usuário")

        if solicitacao.status != StatusSolicitacaoEnum.ABERTO:
            raise InvalidTransition("só solicitações abertas podem ser alteradas")

        # status, destinatário e arquivo não são alterados por aqui
        return self.solicitacao_repo.update_solicitacao(
            solicitacao.id,
            nome_peca=nome_peca,
            material_requerido=material_requerido,
            quantidade=quantidade,
            prioridade=prioridade,
            descricao=descricao,
        )
