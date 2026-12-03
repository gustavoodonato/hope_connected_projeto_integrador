from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.enums.material_impressao_enum import MaterialImpressaoEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


class CreateImpressoraUsecase:
    def __init__(self, user_repo: IUserRepository, impressora_repo: IImpressoraRepository):
        self.user_repo = user_repo
        self.impressora_repo = impressora_repo

    def __call__(self, requester_id: int, marca_modelo: str,
                 tecnologia: TecnologiaImpressoraEnum, material: MaterialImpressaoEnum,
                 volume_impressao: VolumeImpressao) -> Impressora:
        try:
            requester = self.user_repo.get_user(requester_id)
        except NoItemsFound:
            raise InvalidToken()

        if requester.role != RoleEnum.FORNECEDOR:
            raise ForbiddenAction("cadastrar impressora")

        impressora = Impressora(
            id_usuario_fornecedor=requester.id,
            marca_modelo=marca_modelo,
            tecnologia=tecnologia,
            material=material,
            volume_impressao=volume_impressao,
        )
        return self.impressora_repo.create_impressora(impressora)