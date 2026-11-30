from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.entities.user import User
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


def buscar_requester(user_repo, requester_id: int) -> User:
    try:
        return user_repo.get_user(requester_id)
    except NoItemsFound:
        raise InvalidToken()


def buscar_solicitacao_do_dono(user_repo, solicitacao_repo, solicitacao_id: int,
                               requester_id: int, acao: str) -> Solicitacao:
    """Só o usuário AACD que criou a solicitação passa."""
    requester = buscar_requester(user_repo, requester_id)

    if requester.role != RoleEnum.AACD:
        raise ForbiddenAction(acao)

    solicitacao = solicitacao_repo.get_solicitacao(solicitacao_id)
    if solicitacao.id_usuario_solicitante != requester.id:
        raise ForbiddenAction(acao)
    return solicitacao


def buscar_solicitacao_visivel(user_repo, solicitacao_repo, solicitacao_id: int,
                               requester_id: int, acao: str) -> Solicitacao:
    """AACD: só as suas. Fornecedor: as abertas e as que ele aceitou."""
    requester = buscar_requester(user_repo, requester_id)
    solicitacao = solicitacao_repo.get_solicitacao(solicitacao_id)

    if requester.role == RoleEnum.AACD:
        if solicitacao.id_usuario_solicitante != requester.id:
            raise ForbiddenAction(acao)
    elif requester.role == RoleEnum.FORNECEDOR:
        if (solicitacao.status != StatusSolicitacaoEnum.ABERTO
                and solicitacao.id_usuario_destinatario != requester.id):
            raise ForbiddenAction(acao)
    else:
        raise ForbiddenAction(acao)
    return solicitacao
