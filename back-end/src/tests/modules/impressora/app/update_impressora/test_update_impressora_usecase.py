import pytest

from src.modules.impressora.app.update_impressora.update_impressora_usecase import UpdateImpressoraUsecase
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import (
    ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound)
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
    return UpdateImpressoraUsecase(UserRepositoryMock(), repo)


def cadastrar(repo, fornecedor_id=456, status=DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Original",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))


class Test_UpdateImpressoraUsecase:
    def test_updates_the_name_and_keeps_the_rest(self, usecase, repo):
        criada = cadastrar(repo)

        atual = usecase(impressora_id=criada.id, requester_id=456, marca_modelo="Novo Nome")

        assert atual.marca_modelo == "Novo Nome"
        assert atual.tecnologia == TecnologiaImpressoraEnum.FDM
        assert atual.volume_impressao == criada.volume_impressao
        assert atual.id_usuario_fornecedor == 456
        assert repo.get_impressora(criada.id).marca_modelo == "Novo Nome"   # foi salvo

    def test_updates_technology_and_volume(self, usecase, repo):
        criada = cadastrar(repo)

        atual = usecase(impressora_id=criada.id, requester_id=456,
                        tecnologia=TecnologiaImpressoraEnum.SLA,
                        volume_impressao=VolumeImpressao(x_mm=100, y_mm=120, z_mm=150))

        assert atual.tecnologia == TecnologiaImpressoraEnum.SLA
        assert atual.volume_impressao.z_mm == 150

    def test_switch_toggles_between_available_and_inactive(self, usecase, repo):
        criada = cadastrar(repo)

        desligada = usecase(impressora_id=criada.id, requester_id=456, status_disponibilidade=INATIVA)
        assert desligada.status_disponibilidade == INATIVA

        ligada = usecase(impressora_id=criada.id, requester_id=456, status_disponibilidade=DISPONIVEL)
        assert ligada.status_disponibilidade == DISPONIVEL

    def test_another_fornecedor_is_forbidden(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(ForbiddenAction):
            usecase(impressora_id=criada.id, requester_id=789, marca_modelo="Invasor")
        assert repo.get_impressora(criada.id).marca_modelo == "Original"

    def test_aacd_is_forbidden(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(ForbiddenAction):
            usecase(impressora_id=criada.id, requester_id=123, marca_modelo="Invasor")

    def test_printer_in_use_cannot_be_changed(self, usecase, repo):
        criada = cadastrar(repo, status=EM_USO)
        with pytest.raises(InvalidTransition):
            usecase(impressora_id=criada.id, requester_id=456, status_disponibilidade=INATIVA)
        with pytest.raises(InvalidTransition):
            usecase(impressora_id=criada.id, requester_id=456, marca_modelo="Outro")
        assert repo.get_impressora(criada.id).status_disponibilidade == EM_USO

    def test_status_in_use_cannot_be_set_by_hand(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(InvalidTransition):
            usecase(impressora_id=criada.id, requester_id=456, status_disponibilidade=EM_USO)
        assert repo.get_impressora(criada.id).status_disponibilidade == DISPONIVEL

    def test_not_found(self, usecase):
        with pytest.raises(NoItemsFound):
            usecase(impressora_id=99999, requester_id=456, marca_modelo="X")

    def test_requester_that_does_not_exist(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(InvalidToken):
            usecase(impressora_id=criada.id, requester_id=999, marca_modelo="X")

    def test_invalid_value_keeps_the_original(self, usecase, repo):
        criada = cadastrar(repo)
        with pytest.raises(EntityError):
            usecase(impressora_id=criada.id, requester_id=456, marca_modelo="   ")
        assert repo.get_impressora(criada.id).marca_modelo == "Original"
    def test_updates_material(self, usecase, repo):
        criada = cadastrar(repo)
        atual = usecase(impressora_id=criada.id, requester_id=456, material_impressao="PETG")
        assert atual.material_impressao == "PETG"
        assert repo.get_impressora(criada.id).material_impressao == "PETG"
