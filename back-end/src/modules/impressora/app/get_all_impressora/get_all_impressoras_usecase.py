from typing import List, Optional

from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


class GetAllImpressorasUsecase:
    def __init__(self, user_repo: IUserRepository, impressora_repo: IImpressoraRepository):
        self.user_repo = user_repo
        self.impressora_repo = impressora_repo

    def __call__(self, requester_id: int, fornecedor_id: Optional[int] = None) -> List[Impressora]:
        try:
            requester = self.user_repo.get_user(requester_id)
        except NoItemsFound:
            raise InvalidToken()

        if requester.role == RoleEnum.FORNECEDOR:
            # a empresa só enxerga as suas, qualquer que seja o fornecedor_id enviado
            return self.impressora_repo.get_impressoras_by_fornecedor(requester.id)

        if requester.role == RoleEnum.AACD:
            if fornecedor_id is not None:
                return [i for i in self.impressora_repo.get_impressoras_by_fornecedor(fornecedor_id)
                        if i.status_disponibilidade == StatusDisponibilidadeEnum.DISPONIVEL]
            return self.impressora_repo.get_impressoras_disponiveis()

        raise ForbiddenAction("listar impressoras")