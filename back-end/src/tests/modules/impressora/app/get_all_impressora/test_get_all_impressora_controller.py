from datetime import datetime, timedelta, timezone
import jwt
import pytest
from src.modules.impressora.app.get_all_impressora.get_all_impressoras_controller import GetAllImpressorasController
from src.modules.impressora.app.get_all_impressora.get_all_impressoras_usecase import GetAllImpressorasUsecase
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.token_handler import TokenHandler
from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock

def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}

def make_request(requester_id=None, query=None):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(headers=headers, query_params=query or {})

@pytest.fixture
def repo():
    return ImpressoraRepositoryMock()

@pytest.fixture
def controller(repo):
    return GetAllImpressorasController(GetAllImpressorasUsecase(UserRepositoryMock(), repo))


def cadastrar(repo, fornecedor_id, status=StatusDisponibilidadeEnum.DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Impressora de teste",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))


class Test_GetAllImpressorasController:
    def test_fornecedor_lists_his_printers(self, controller, repo):
        minha = cadastrar(repo, 456)
        cadastrar(repo, 789)

        response = controller(make_request(456))

        assert response.status_code == 200
        assert minha.id in {i["id"] for i in response.body["impressoras"]}
        assert all(i["id_usuario_fornecedor"] == 456 for i in response.body["impressoras"])
        assert response.body["total"] == len(response.body["impressoras"])

    def test_aacd_lists_only_available(self, controller, repo):
        ocupada = cadastrar(repo, 456, StatusDisponibilidadeEnum.EM_USO)

        response = controller(make_request(123))

        assert response.status_code == 200
        assert ocupada.id not in {i["id"] for i in response.body["impressoras"]}
        assert all(i["status_disponibilidade"] == "Disponível" for i in response.body["impressoras"])

    def test_aacd_filters_by_fornecedor(self, controller, repo):
        da_empresa = cadastrar(repo, 456)
        cadastrar(repo, 789)

        response = controller(make_request(123, {"fornecedor_id": "456"}))

        assert response.status_code == 200
        assert da_empresa.id in {i["id"] for i in response.body["impressoras"]}
        assert all(i["id_usuario_fornecedor"] == 456 for i in response.body["impressoras"])

    def test_non_numeric_fornecedor_id(self, controller):
        assert controller(make_request(123, {"fornecedor_id": "abc"})).status_code == 400

    def test_token_of_a_user_that_does_not_exist(self, controller):
        assert controller(make_request(999)).status_code == 401

    def test_missing_token(self, controller):
        assert controller(make_request()).status_code == 401

    def test_invalid_token(self, controller):
        assert controller(HttpRequest(headers={"Authorization": "Bearer lixo"})).status_code == 401

    def test_expired_token(self, controller):
        token = TokenHandler.generate(123, expira_em_minutos=-1)
        assert controller(HttpRequest(headers={"Authorization": f"Bearer {token}"})).status_code == 401

    def test_forged_token(self, controller):
        futuro = datetime.now(timezone.utc) + timedelta(minutes=5)
        falso = jwt.encode({"sub": "123", "exp": futuro},
                           "outra-chave-qualquer-com-32-caracteres!", algorithm="HS256")
        assert controller(HttpRequest(headers={"Authorization": f"Bearer {falso}"})).status_code == 401

    def test_old_header_no_longer_works(self, controller):
        assert controller(HttpRequest(headers={"X-Requester-Id": "123"})).status_code == 401

    def test_unexpected_error_returns_500(self):
        def usecase_quebrado(**kwargs):
            raise RuntimeError("falha inesperada")

        assert GetAllImpressorasController(usecase_quebrado)(make_request(123)).status_code == 500