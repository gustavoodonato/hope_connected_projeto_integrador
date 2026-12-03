import pytest

from src.modules.impressora.app.get_impressora.get_impressora_usecase import GetImpressoraUsecase
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound
from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock

DISPONIVEL = StatusDisponibilidadeEnum.DISPONIVEL
EM_USO = StatusDisponibilidadeEnum.EM_USO
INATIVA = StatusDisponibilidadeEnum.INATIVA


@pytest.fixture
def repo():
    return ImpressoraRepositoryMock()


@pytest.fixture
def usecase(repo):
    return GetImpressoraUsecase(UserRepositoryMock(), repo)


def cadastrar(repo, fornecedor_id, status=DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Impressora de teste",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))


class Test_GetImpressoraUsecase:
    @pytest.mark.parametrize("status", [DISPONIVEL, EM_USO, INATIVA])
    def test_dono_sees_it_in_any_status(self, usecase, repo, status):
        criada = cadastrar(repo, 456, status)
        assert usecase(impressora_id=criada.id, requester_id=456).id == criada.id

    def test_another_fornecedor_is_forbidden(self, usecase, repo):
        criada = cadastrar(repo, 456)
        with pytest.raises(ForbiddenAction):
            usecase(impressora_id=criada.id, requester_id=789)

    def test_aacd_sees_an_available_one(self, usecase, repo):
        criada = cadastrar(repo, 456)
        assert usecase(impressora_id=criada.id, requester_id=123).id == criada.id

    @pytest.mark.parametrize("status", [EM_USO, INATIVA])
    def test_aacd_does_not_see_unavailable_ones(self, usecase, repo, status):
        criada = cadastrar(repo, 456, status)
        with pytest.raises(NoItemsFound):
            usecase(impressora_id=criada.id, requester_id=123)

    def test_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(impressora_id=99999, requester_id=456)

    def test_requester_that_does_not_exist(self, usecase, repo):
        criada = cadastrar(repo, 456)
        with pytest.raises(InvalidToken):
            usecase(impressora_id=criada.id, requester_id=999)