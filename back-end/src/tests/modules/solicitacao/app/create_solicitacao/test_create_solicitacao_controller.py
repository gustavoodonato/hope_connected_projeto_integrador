import pytest
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_controller import CreateSolicitacaoController
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_usecase import CreateSolicitacaoUsecase
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest, UploadedFile
from src.shared.helpers.auth import auth


def corpo(**alteracoes):
    base = {"nome_peca": "Prótese de mão", "material_requerido": "PLA"}
    base.update(alteracoes)
    return base


def arquivo(nome="protese.stl", conteudo=b"solid protese"):
    return {"arquivo_3d": UploadedFile(filename=nome, content=conteudo)}


def make_request(body=None, files="padrao", requester_id=123):
    headers = auth(requester_id) if requester_id is not None else {}
    return HttpRequest(body=corpo() if body is None else body, headers=headers,
                       files=arquivo() if files == "padrao" else files)


@pytest.fixture
def controller(user_repo, solicitacao_repo, arquivo_storage):
    return CreateSolicitacaoController(CreateSolicitacaoUsecase(user_repo, solicitacao_repo, arquivo_storage))


class Test_CreateSolicitacaoController:
    def test_created(self, controller):
        response = controller(make_request())

        assert response.status_code == 201
        assert response.body["id_usuario_solicitante"] == 123
        assert response.body["nome_peca"] == "Prótese de mão"
        assert response.body["status"] == "Aberto"
        assert response.body["quantidade"] == 1
        assert response.body["prioridade"] == "Média"
        assert response.body["arquivo_3d"]["nome_original"] == "protese.stl"

    def test_optional_fields(self, controller):
        response = controller(make_request(corpo(quantidade="3", prioridade="Alta", descricao="Uso diário")))

        assert response.status_code == 201
        assert response.body["quantidade"] == 3
        assert response.body["prioridade"] == "Alta"
        assert response.body["descricao"] == "Uso diário"

    def test_owner_status_and_destinatario_come_from_the_server(self, controller):
        response = controller(make_request(corpo(
            id=999, id_usuario_solicitante=789, id_usuario_destinatario=456, status="Concluído")))

        assert response.status_code == 201
        assert response.body["id_usuario_solicitante"] == 123
        assert response.body["id_usuario_destinatario"] is None
        assert response.body["status"] == "Aberto"
        assert response.body["id"] != 999

    def test_without_token(self, controller):
        assert controller(make_request(requester_id=None)).status_code == 401

    def test_fornecedor_is_forbidden(self, controller):
        assert controller(make_request(requester_id=456)).status_code == 403

    def test_unknown_user_in_token(self, controller):
        assert controller(make_request(requester_id=999)).status_code == 401

    @pytest.mark.parametrize("campo", ["nome_peca", "material_requerido"])
    def test_missing_required_field(self, controller, campo):
        body = corpo()
        del body[campo]
        assert controller(make_request(body)).status_code == 400

    def test_missing_file(self, controller):
        assert controller(make_request(files={})).status_code == 400

    def test_file_without_name(self, controller):
        assert controller(make_request(files=arquivo(nome=""))).status_code == 400

    @pytest.mark.parametrize("nome", ["virus.exe", "semextensao"])
    def test_invalid_extension(self, controller, nome):
        assert controller(make_request(files=arquivo(nome=nome))).status_code == 400

    def test_empty_file(self, controller):
        assert controller(make_request(files=arquivo(conteudo=b""))).status_code == 400

    @pytest.mark.parametrize("alteracao", [
        {"prioridade": "URGENTE"}, {"quantidade": "abc"}, {"quantidade": 0},
        {"nome_peca": "   "}, {"nome_peca": 123}, {"descricao": "   "}])
    def test_invalid_values(self, controller, alteracao):
        assert controller(make_request(corpo(**alteracao))).status_code == 400
