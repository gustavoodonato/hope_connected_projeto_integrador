import pytest
from src.modules.impressora.app.get_all_impressora.get_all_impressoras_usecase import GetAllImpressorasUsecase
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.helpers.errors.usecase_errors import InvalidToken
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
    return GetAllImpressorasUsecase(UserRepositoryMock(), repo)

def cadastrar(repo, fornecedor_id, status=DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Impressora de teste",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))

def ids(impressoras):
    return {i.id for i in impressoras}

class Test_GetAllImpressorasUsecase:
    def test_fornecedor_sees_only_his_own_in_any_status(self, usecase, repo):
        minhas = [cadastrar(repo, 456, s) for s in (DISPONIVEL, EM_USO, INATIVA)]
        de_outro = cadastrar(repo, 789)

        resultado = usecase(requester_id=456)

        assert ids(minhas) <= ids(resultado)
        assert de_outro.id not in ids(resultado)
        assert all(i.id_usuario_fornecedor == 456 for i in resultado)

    def test_fornecedor_cannot_peek_at_another_one(self, usecase, repo):
        cadastrar(repo, 789)

        resultado = usecase(requester_id=456, fornecedor_id=789)

        assert all(i.id_usuario_fornecedor == 456 for i in resultado)

    def test_aacd_sees_only_available_ones(self, usecase, repo):
        livre_a = cadastrar(repo, 456)
        livre_b = cadastrar(repo, 789)
        ocupada = cadastrar(repo, 456, EM_USO)
        inativa = cadastrar(repo, 456, INATIVA)

        resultado = usecase(requester_id=123)

        assert {livre_a.id, livre_b.id} <= ids(resultado)
        assert not ({ocupada.id, inativa.id} & ids(resultado))
        assert all(i.status_disponibilidade == DISPONIVEL for i in resultado)

    def test_aacd_filters_by_fornecedor(self, usecase, repo):
        da_empresa = cadastrar(repo, 456)
        de_outra = cadastrar(repo, 789)
        ocupada = cadastrar(repo, 456, EM_USO)

        resultado = usecase(requester_id=123, fornecedor_id=456)

        assert da_empresa.id in ids(resultado)
        assert de_outra.id not in ids(resultado)
        assert ocupada.id not in ids(resultado)
        assert all(i.id_usuario_fornecedor == 456 for i in resultado)

    def test_empty_list_for_a_fornecedor_without_printers(self, usecase):
        assert usecase(requester_id=123, fornecedor_id=555) == []

    def test_requester_that_does_not_exist(self, usecase):
        with pytest.raises(InvalidToken):
            usecase(requester_id=999)