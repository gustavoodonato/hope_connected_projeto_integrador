from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


def buscar_impressora_do_dono(user_repo, impressora_repo, impressora_id: int,
                              requester_id: int, acao: str) -> Impressora:
    try:
        requester = user_repo.get_user(requester_id)
    except NoItemsFound:
        raise InvalidToken()

    if requester.role != RoleEnum.FORNECEDOR:
        raise ForbiddenAction(acao)

    impressora = impressora_repo.get_impressora(impressora_id)
    if impressora.id_usuario_fornecedor != requester.id:
        raise ForbiddenAction(acao)
    return impressora