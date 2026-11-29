from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


class GetImpressoraUsecase:
    def __init__(self, user_repo: IUserRepository, impressora_repo: IImpressoraRepository):
        self.user_repo = user_repo
        self.impressora_repo = impressora_repo

    def __call__(self, impressora_id: int, requester_id: int) -> Impressora:
        try:
            requester = self.user_repo.get_user(requester_id)
        except NoItemsFound:
            raise InvalidToken()

        impressora = self.impressora_repo.get_impressora(impressora_id)

        if requester.role == RoleEnum.FORNECEDOR:
            if impressora.id_usuario_fornecedor != requester.id:
                raise ForbiddenAction("ver impressora de outra empresa")
            return impressora

        if requester.role == RoleEnum.AACD:
            if impressora.status_disponibilidade != StatusDisponibilidadeEnum.DISPONIVEL:
                raise NoItemsFound("impressora_id")
            return impressora

        raise ForbiddenAction("ver impressora")