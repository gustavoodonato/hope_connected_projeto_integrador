from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import InvalidTransition
from src.shared.helpers.impressora_access import buscar_impressora_do_dono

class DeleteImpressoraUsecase:
    def __init__(self, user_repo: IUserRepository, impressora_repo: IImpressoraRepository):
        self.user_repo = user_repo
        self.impressora_repo = impressora_repo

    def __call__(self, impressora_id: int, requester_id: int) -> Impressora:
        impressora = buscar_impressora_do_dono(
            self.user_repo, self.impressora_repo, impressora_id, requester_id,
            "apagar impressora de outra empresa")

        if impressora.status_disponibilidade == StatusDisponibilidadeEnum.EM_USO:
            raise InvalidTransition("impressora em uso não pode ser apagada")

        return self.impressora_repo.delete_impressora(impressora.id)