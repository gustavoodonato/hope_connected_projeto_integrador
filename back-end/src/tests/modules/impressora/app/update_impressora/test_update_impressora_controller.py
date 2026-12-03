from datetime import datetime, timedelta, timezone
import jwt
import pytest
from src.modules.impressora.app.update_impressora.update_impressora_controller import UpdateImpressoraController
from src.modules.impressora.app.update_impressora.update_impressora_usecase import UpdateImpressoraUsecase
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
    return UpdateImpressoraController(UpdateImpressoraUsecase(UserRepositoryMock(), repo))

def cadastrar(repo, fornecedor_id=456, status=DISPONIVEL):
    return repo.create_impressora(Impressora(
        id_usuario_fornecedor=fornecedor_id, marca_modelo="Original",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=200, y_mm=200, z_mm=200),
        status_disponibilidade=status,
        material_impressao="PLA",))

def make_request(impressora_id, body, requester_id=456, headers=None):
    if headers is None:
        headers = auth(requester_id)
    return HttpRequest(body=body, headers=headers,
                       query_params={"impressora_id": str(impressora_id)})


class Test_UpdateImpressoraController:
    def test_update_name(self, controller, repo):
        criada = cadastrar(repo)

        response = controller(make_request(criada.id, {"marca_modelo": "Novo Nome"}))

        assert response.status_code == 200
        assert response.body["marca_modelo"] == "Novo Nome"
        assert response.body["tecnologia"] == "FDM"
        assert repo.get_impressora(criada.id).marca_modelo == "Novo Nome"

    def test_update_technology_and_volume(self, controller, repo):
        criada = cadastrar(repo)

        response = controller(make_request(criada.id, {
            "tecnologia": "Polyjet", "volume_impressao": {"x_mm": 300, "y_mm": 200, "z_mm": 100}}))

        assert response.status_code == 200
        assert response.body["tecnologia"] == "Polyjet"
        assert response.body["volume_impressao"]["x_mm"] == 300

    def test_switch_off_and_on(self, controller, repo):
        criada = cadastrar(repo)

        off = controller(make_request(criada.id, {"status_disponibilidade": "Inativa"}))
        on = controller(make_request(criada.id, {"status_disponibilidade": "Disponível"}))

        assert off.body["status_disponibilidade"] == "Inativa"
        assert on.body["status_disponibilidade"] == "Disponível"

    def test_owner_and_id_cannot_be_changed(self, controller, repo):
        criada = cadastrar(repo)

        response = controller(make_request(criada.id, {
            "marca_modelo": "Novo", "id": 999, "id_usuario_fornecedor": 789}))

        assert response.status_code == 200
        assert response.body["id"] == criada.id
        assert response.body["id_usuario_fornecedor"] == 456

    def test_printer_in_use_is_locked(self, controller, repo):
        criada = cadastrar(repo, status=EM_USO)

        response = controller(make_request(criada.id, {"status_disponibilidade": "Inativa"}))

        assert response.status_code == 409
        assert repo.get_impressora(criada.id).status_disponibilidade == EM_USO

    def test_status_in_use_cannot_be_set_by_hand(self, controller, repo):
        criada = cadastrar(repo)
        assert controller(make_request(criada.id, {"status_disponibilidade": "Em Uso"})).status_code == 409

    def test_another_fornecedor_is_forbidden(self, controller, repo):
        criada = cadastrar(repo)

        response = controller(make_request(criada.id, {"marca_modelo": "Invasor"}, requester_id=789))

        assert response.status_code == 403
        assert repo.get_impressora(criada.id).marca_modelo == "Original"

    def test_aacd_is_forbidden(self, controller, repo):
        criada = cadastrar(repo)
        assert controller(make_request(criada.id, {"marca_modelo": "X"}, requester_id=123)).status_code == 403

    def test_not_found(self, controller):
        assert controller(make_request(99999, {"marca_modelo": "X"})).status_code == 404

    def test_token_of_a_user_that_does_not_exist(self, controller, repo):
        criada = cadastrar(repo)
        assert controller(make_request(criada.id, {"marca_modelo": "X"}, requester_id=999)).status_code == 401

    def test_empty_body(self, controller, repo):
        criada = cadastrar(repo)
        assert controller(make_request(criada.id, {})).status_code == 400

    def test_only_fields_that_cannot_change(self, controller, repo):
        criada = cadastrar(repo)
        assert controller(make_request(criada.id, {"id_usuario_fornecedor": 789})).status_code == 400

    @pytest.mark.parametrize("body", [
        {"marca_modelo": 123},
        {"marca_modelo": "   "},
        {"marca_modelo": "x" * 121},
        {"tecnologia": "XYZ"},
        {"tecnologia": 5},
        {"status_disponibilidade": "Livre"},
        {"volume_impressao": "220"},
        {"volume_impressao": {"x_mm": 0, "y_mm": 1, "z_mm": 1}},
        {"volume_impressao": {"x_mm": 1, "y_mm": 1}},
    ])
    def test_invalid_body_changes_nothing(self, controller, repo, body):
        criada = cadastrar(repo)

        assert controller(make_request(criada.id, body)).status_code == 400
        assert repo.get_impressora(criada.id).marca_modelo == "Original"

    def test_non_numeric_id(self, controller):
        assert controller(make_request("abc", {"marca_modelo": "X"})).status_code == 400

    # --- token ---
    @pytest.mark.parametrize("headers", list(HEADERS_INVALIDOS.values()), ids=list(HEADERS_INVALIDOS))
    def test_invalid_credentials_change_nothing(self, controller, repo, headers):
        criada = cadastrar(repo)

        response = controller(make_request(criada.id, {"marca_modelo": "Invasor"}, headers=headers))

        assert response.status_code == 401
        assert repo.get_impressora(criada.id).marca_modelo == "Original"

    def test_unexpected_error_returns_500(self):
        def usecase_quebrado(**kwargs):
            raise RuntimeError("falha inesperada")

        controller = UpdateImpressoraController(usecase_quebrado)
        assert controller(make_request(1, {"marca_modelo": "X"})).status_code == 500