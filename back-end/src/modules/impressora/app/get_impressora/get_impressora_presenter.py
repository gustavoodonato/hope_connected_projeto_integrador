from flask import request
from src.modules.impressora.app.get_impressora.get_impressora_controller import GetImpressoraController
from src.modules.impressora.app.get_impressora.get_impressora_usecase import GetImpressoraUsecase
from src.shared.dependencies import impressora_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = GetImpressoraController(GetImpressoraUsecase(user_repo, impressora_repo))

def get_impressora_presenter(impressora_id):
    response = controller(to_http_request(request, impressora_id=impressora_id))
    return to_flask_response(response)