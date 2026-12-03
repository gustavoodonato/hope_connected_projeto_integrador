import pytest
from src.modules.impressora.app.create_impressora.create_impressora_usecase import CreateImpressoraUsecase
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken
from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock

volume = VolumeImpressao(x_mm=220, y_mm=220, z_mm=250)

@pytest.fixture
def impressora_repo():
    return ImpressoraRepositoryMock()

@pytest.fixture
def usecase(impressora_repo):
    return CreateImpressoraUsecase(UserRepositoryMock(), impressora_repo)

def criar(usecase, requester_id=456, marca_modelo="Creality Ender 3 V2", material_impressao="PLA"):
    return usecase(requester_id=requester_id, marca_modelo=marca_modelo,
                   tecnologia=TecnologiaImpressoraEnum.FDM, volume_impressao=volume,
                   material_impressao=material_impressao)

class Test_CreateImpressoraUsecase:
    def test_fornecedor_creates(self, usecase):
        impressora = criar(usecase)

        assert impressora.id_usuario_fornecedor == 456
        assert impressora.marca_modelo == "Creality Ender 3 V2"
        assert impressora.tecnologia == TecnologiaImpressoraEnum.FDM
        assert impressora.status_disponibilidade == StatusDisponibilidadeEnum.DISPONIVEL

    def test_is_saved(self, usecase, impressora_repo):
        impressora = criar(usecase)
        assert impressora_repo.get_impressora(impressora.id).marca_modelo == "Creality Ender 3 V2"

    def test_text_is_trimmed(self, usecase):
        assert criar(usecase, marca_modelo="  Ender 3  ").marca_modelo == "Ender 3"

    def test_aacd_is_forbidden(self, usecase, impressora_repo):
        with pytest.raises(ForbiddenAction):
            criar(usecase, requester_id=123)
        assert impressora_repo.get_impressoras_by_fornecedor(123) == []

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            criar(usecase, requester_id=999)

    @pytest.mark.parametrize("nome", ["   ", "x" * 121])
    def test_invalid_marca_modelo(self, usecase, nome):
        with pytest.raises(EntityError):
            criar(usecase, marca_modelo=nome)