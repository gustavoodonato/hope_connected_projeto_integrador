from typing import Optional

from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import InvalidTransition
from src.shared.helpers.impressora_access import buscar_impressora_do_dono


class UpdateImpressoraUsecase:
    def __init__(self, user_repo: IUserRepository, impressora_repo: IImpressoraRepository):
        self.user_repo = user_repo
        self.impressora_repo = impressora_repo

    def __call__(self, impressora_id: int, requester_id: int, marca_modelo: Optional[str] = None, tecnologia: Optional[TecnologiaImpressoraEnum] = None,
                    volume_impressao: Optional[VolumeImpressao] = None,
                    material_impressao: Optional[str] = None,
                    status_disponibilidade: Optional[StatusDisponibilidadeEnum] = None) -> Impressora:
        impressora = buscar_impressora_do_dono(
            self.user_repo, self.impressora_repo, impressora_id, requester_id,
            "alterar impressora de outra empresa")

        if impressora.status_disponibilidade == StatusDisponibilidadeEnum.EM_USO:
            raise InvalidTransition("impressora em uso não pode ser alterada")

        if status_disponibilidade == StatusDisponibilidadeEnum.EM_USO:
            raise InvalidTransition("o status Em Uso é definido pelo sistema")

        return self.impressora_repo.update_impressora(
            impressora.id,
            marca_modelo=marca_modelo,
            tecnologia=tecnologia,
            volume_impressao=volume_impressao,
            material_impressao=material_impressao,
            status_disponibilidade=status_disponibilidade,
        )