from flask import request
from src.modules.impressora.app.create_impressora.create_impressora_controller import CreateImpressoraController
from src.modules.impressora.app.create_impressora.create_impressora_usecase import CreateImpressoraUsecase
from src.shared.dependencies import impressora_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = CreateImpressoraController(CreateImpressoraUsecase(user_repo, impressora_repo))


def create_impressora_presenter():
    response = controller(to_http_request(request))
    return to_flask_response(response)