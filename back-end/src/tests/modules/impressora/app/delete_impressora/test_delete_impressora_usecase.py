import pytest

from src.modules.impressora.app.delete_impressora.delete_impressora_usecase import DeleteImpressoraUsecase
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound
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
    return DeleteImpressoraUsecase(UserRepositoryMock(), repo)

def cadastrar(repo, fornecedor_id=456, status=DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Apagar",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))

class Test_DeleteImpressoraUsecase:
    @pytest.mark.parametrize("status", [DISPONIVEL, INATIVA])
    def test_dono_deletes_it(self, usecase, repo, status):
        criada = cadastrar(repo, status=status)

        apagada = usecase(impressora_id=criada.id, requester_id=456)

        assert apagada.id == criada.id
        with pytest.raises(NoItemsFound):
            repo.get_impressora(criada.id)

    def test_printer_in_use_cannot_be_deleted(self, usecase, repo):
        criada = cadastrar(repo, status=EM_USO)
        with pytest.raises(InvalidTransition):
            usecase(impressora_id=criada.id, requester_id=456)
        assert repo.get_impressora(criada.id).id == criada.id

    def test_another_fornecedor_is_forbidden(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(ForbiddenAction):
            usecase(impressora_id=criada.id, requester_id=789)
        assert repo.get_impressora(criada.id).id == criada.id

    def test_aacd_is_forbidden(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(ForbiddenAction):
            usecase(impressora_id=criada.id, requester_id=123)

    def test_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(impressora_id=99999, requester_id=456)

    def test_requester_that_does_not_exist(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(InvalidToken):
            usecase(impressora_id=criada.id, requester_id=999)