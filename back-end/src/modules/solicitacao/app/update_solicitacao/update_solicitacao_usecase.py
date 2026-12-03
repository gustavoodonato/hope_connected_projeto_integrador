from typing import Optional

from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidTransition
from src.shared.helpers.solicitcao_acess import buscar_requester, buscar_solicitacao_do_dono

class UpdateSolicitacaoUsecase:
    def __init__(self, user_repo: IUserRepository, solicitacao_repo: ISolicitacaoRepository):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo

    def __call__(self, solicitacao_id: int, requester_id: int,
                 nome_peca: Optional[str] = None, material_requerido: Optional[str] = None,
                 quantidade: Optional[int] = None,
                 prioridade: Optional[PrioridadeSolicitacaoEnum] = None,
                 descricao: Optional[str] = None,
                 status: Optional[StatusSolicitacaoEnum] = None) -> Solicitacao:

        # resposta da empresa (aceitar/recusar/concluir): fluxo separado da edição pelo dono
        if status is not None:
            return self._responder(solicitacao_id, requester_id, status)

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

    def _responder(self, solicitacao_id: int, requester_id: int,
                   status: StatusSolicitacaoEnum) -> Solicitacao:
        requester = buscar_requester(self.user_repo, requester_id)
        if requester.role != RoleEnum.FORNECEDOR:
            raise ForbiddenAction("responder solicitação")

        solicitacao = self.solicitacao_repo.get_solicitacao(solicitacao_id)   # confirme o nome do método no repositório

        # concluir: só a empresa que aceitou e só se estiver em produção
        if status == StatusSolicitacaoEnum.CONCLUIDO:
            if solicitacao.status != StatusSolicitacaoEnum.EM_PRODUCAO:
                raise InvalidTransition("só solicitações em produção podem ser concluídas")
            if solicitacao.id_usuario_destinatario != requester.id:
                raise ForbiddenAction("concluir solicitação de outra empresa")
            return self.solicitacao_repo.update_solicitacao(
                solicitacao.id,
                status=StatusSolicitacaoEnum.CONCLUIDO,
            )

        # aceitar e recusar: só solicitações abertas
        if solicitacao.status != StatusSolicitacaoEnum.ABERTO:
            raise InvalidTransition("só solicitações abertas podem ser respondidas")

        if status == StatusSolicitacaoEnum.EM_PRODUCAO:
            return self.solicitacao_repo.update_solicitacao(
                solicitacao.id,
                status=StatusSolicitacaoEnum.EM_PRODUCAO,
                id_usuario_destinatario=requester.id,
            )

        if status == StatusSolicitacaoEnum.RECUSADA:
            return self.solicitacao_repo.update_solicitacao(
                solicitacao.id,
                status=StatusSolicitacaoEnum.RECUSADA,
            )

        raise ForbiddenAction("alterar para este status")