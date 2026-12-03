from datetime import datetime, timedelta, timezone

import jwt
import pytest

from src.modules.impressora.app.get_impressora.get_impressora_controller import GetImpressoraController
from src.modules.impressora.app.get_impressora.get_impressora_usecase import GetImpressoraUsecase
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.token_handler import TokenHandler
from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock

DISPONIVEL = StatusDisponibilidadeEnum.DISPONIVEL
EM_USO = StatusDisponibilidadeEnum.EM_USO

def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}

FUTURO = datetime.now(timezone.utc) + timedelta(minutes=5)
HEADERS_INVALIDOS = {
    "sem_token": {},
    "token_lixo": {"Authorization": "Bearer lixo"},
    "token_expirado": {"Authorization": f"Bearer {TokenHandler.generate(456, expira_em_minutos=-1)}"},
    "token_forjado": {"Authorization": "Bearer " + jwt.encode(
        {"sub": "456", "exp": FUTURO}, "outra-chave-qualquer-com-32-caracteres!", algorithm="HS256")},
    "header_antigo": {"X-Requester-Id": "456"},
}

@pytest.fixture
def repo():
    return ImpressoraRepositoryMock()

@pytest.fixture
def controller(repo):
    return GetImpressoraController(GetImpressoraUsecase(UserRepositoryMock(), repo))

def cadastrar(repo, fornecedor_id, status=DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Impressora de teste",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))


def make_request(impressora_id, headers):
    return HttpRequest(headers=headers, query_params={"impressora_id": str(impressora_id)})


class Test_GetImpressoraController:
    def test_dono_gets_his_printer(self, controller, repo):
        criada = cadastrar(repo, 456, EM_USO)

        response = controller(make_request(criada.id, auth(456)))

        assert response.status_code == 200
        assert response.body["id"] == criada.id
        assert response.body["status_disponibilidade"] == "Em Uso"
        assert response.body["volume_impressao"] == {"x_mm": 200, "y_mm": 200, "z_mm": 200}

    def test_aacd_gets_an_available_one(self, controller, repo):
        criada = cadastrar(repo, 456)
        assert controller(make_request(criada.id, auth(123))).status_code == 200

    def test_aacd_cannot_get_one_in_use(self, controller, repo):
        criada = cadastrar(repo, 456, EM_USO)
        assert controller(make_request(criada.id, auth(123))).status_code == 404

    def test_another_fornecedor_is_forbidden(self, controller, repo):
        criada = cadastrar(repo, 456)
        assert controller(make_request(criada.id, auth(789))).status_code == 403

    def test_not_found(self, controller):
        assert controller(make_request(99999, auth(456))).status_code == 404

    def test_non_numeric_id(self, controller):
        assert controller(make_request("abc", auth(456))).status_code == 400

    def test_token_of_a_user_that_does_not_exist(self, controller, repo):
        criada = cadastrar(repo, 456)
        assert controller(make_request(criada.id, auth(999))).status_code == 401

    @pytest.mark.parametrize("headers", list(HEADERS_INVALIDOS.values()), ids=list(HEADERS_INVALIDOS))
    def test_invalid_credentials(self, controller, repo, headers):
        criada = cadastrar(repo, 456)
        assert controller(make_request(criada.id, headers)).status_code == 401

    def test_unexpected_error_returns_500(self):
        def usecase_quebrado(**kwargs):
            raise RuntimeError("falha inesperada")

        controller = GetImpressoraController(usecase_quebrado)
        assert controller(make_request(1, auth(456))).status_code == 500