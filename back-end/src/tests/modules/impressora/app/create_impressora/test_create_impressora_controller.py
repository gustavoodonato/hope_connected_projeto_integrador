from datetime import datetime, timedelta, timezone
import jwt
import pytest
from src.modules.impressora.app.create_impressora.create_impressora_controller import CreateImpressoraController
from src.modules.impressora.app.create_impressora.create_impressora_usecase import CreateImpressoraUsecase
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest
from src.shared.helpers.token_handler import TokenHandler
from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock

def auth(user_id) -> dict:
    return {"Authorization": f"Bearer {TokenHandler.generate(user_id)}"}

def corpo(**alteracoes):
    base = {"marca_modelo": "Creality Ender 3 V2", "tecnologia": "FDM",
            "volume_impressao": {"x_mm": 220, "y_mm": 220, "z_mm": 250},
            "material_impressao": "PLA"}
    base.update(alteracoes)
    return base

def make_request(body, requester_id=456):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(body=body, headers=headers)

@pytest.fixture
def controller():
    return CreateImpressoraController(
        CreateImpressoraUsecase(UserRepositoryMock(), ImpressoraRepositoryMock()))

class Test_CreateImpressoraController:
    def test_created(self, controller):
        response = controller(make_request(corpo()))

        assert response.status_code == 201
        assert response.body["id_usuario_fornecedor"] == 456
        assert response.body["status_disponibilidade"] == "Disponível"
        assert response.body["volume_impressao"] == {"x_mm": 220, "y_mm": 220, "z_mm": 250}

    @pytest.mark.parametrize("tecnologia", ["FDM", "SLA", "DLP", "SLS", "DLMS",
                                            "Polyjet", "EBM", "SLM", "MJF"])
    def test_every_option_of_the_form_is_accepted(self, controller, tecnologia):
        assert controller(make_request(corpo(tecnologia=tecnologia))).status_code == 201

    def test_owner_and_status_come_from_the_server(self, controller):
        response = controller(make_request(corpo(
            id=999, id_usuario_fornecedor=789, status_disponibilidade="Em Uso")))

        assert response.status_code == 201
        assert response.body["id_usuario_fornecedor"] == 456
        assert response.body["status_disponibilidade"] == "Disponível"
        assert response.body["id"] != 999

    def test_extra_fields_from_the_form_are_ignored(self, controller):
        response = controller(make_request(corpo(temp_bico=240, nivelamento="manual")))
        assert response.status_code == 201

    def test_aacd_is_forbidden(self, controller):
        assert controller(make_request(corpo(), requester_id=123)).status_code == 403

    def test_token_of_a_user_that_does_not_exist(self, controller):
        assert controller(make_request(corpo(), requester_id=999)).status_code == 401

    @pytest.mark.parametrize("campo", ["marca_modelo", "tecnologia", "volume_impressao", "material_impressao"])
    def test_missing_field(self, controller, campo):
        body = corpo()
        del body[campo]
        assert controller(make_request(body)).status_code == 400

    @pytest.mark.parametrize("campo,valor", [("marca_modelo", 123), ("marca_modelo", "   "),
                                             ("tecnologia", 123), ("tecnologia", "XYZ"),
                                             ("volume_impressao", "220"),
                                             ("material_impressao", 123), ("material_impressao", "   "),
                                             ("material_impressao", "x" * 13)])
    def test_invalid_field(self, controller, campo, valor):
        assert controller(make_request(corpo(**{campo: valor}))).status_code == 400

    @pytest.mark.parametrize("volume", [
        {"x_mm": 0, "y_mm": 220, "z_mm": 250},
        {"x_mm": -5, "y_mm": 220, "z_mm": 250},
        {"x_mm": 220, "y_mm": 220},
        {"x_mm": "abc", "y_mm": 220, "z_mm": 250},
        {"x_mm": 220, "y_mm": 220, "z_mm": 250, "extra": 1},
        {},
    ])
    def test_invalid_volume(self, controller, volume):
        assert controller(make_request(corpo(volume_impressao=volume))).status_code == 400

    def test_marca_modelo_too_long(self, controller):
        assert controller(make_request(corpo(marca_modelo="x" * 121))).status_code == 400

    def test_missing_token(self, controller):
        assert controller(make_request(corpo(), requester_id=None)).status_code == 401

    def test_invalid_token(self, controller):
        request = HttpRequest(body=corpo(), headers={"Authorization": "Bearer lixo"})
        assert controller(request).status_code == 401

    def test_expired_token(self, controller):
        token = TokenHandler.generate(456, expira_em_minutos=-1)
        request = HttpRequest(body=corpo(), headers={"Authorization": f"Bearer {token}"})
        assert controller(request).status_code == 401

    def test_forged_token(self, controller):
        futuro = datetime.now(timezone.utc) + timedelta(minutes=5)
        falso = jwt.encode({"sub": "456", "exp": futuro},
                           "outra-chave-qualquer-com-32-caracteres!", algorithm="HS256")
        request = HttpRequest(body=corpo(), headers={"Authorization": f"Bearer {falso}"})
        assert controller(request).status_code == 401

    def test_old_header_no_longer_works(self, controller):
        request = HttpRequest(body=corpo(), headers={"X-Requester-Id": "456"})
        assert controller(request).status_code == 401

    # --- erro inesperado ---
    def test_unexpected_error_returns_500(self):
        def usecase_quebrado(**kwargs):
            raise RuntimeError("falha inesperada")

        assert CreateImpressoraController(usecase_quebrado)(make_request(corpo())).status_code == 500
    def test_material_with_exactly_12_chars_and_trimmed(self, controller):
        assert controller(make_request(corpo(material_impressao="x" * 12))).status_code == 201
        r = controller(make_request(corpo(material_impressao="  PETG  ")))
        assert r.status_code == 201 and r.body["material_impressao"] == "PETG"
