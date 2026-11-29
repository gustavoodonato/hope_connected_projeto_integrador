from flask import request

from src.modules.impressora.app.get_all_impressora.get_all_impressoras_controller import GetAllImpressorasController
from src.modules.impressora.app.get_all_impressora.get_all_impressoras_usecase import GetAllImpressorasUsecase
from src.shared.dependencies import impressora_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = GetAllImpressorasController(GetAllImpressorasUsecase(user_repo, impressora_repo))


def get_all_impressoras_presenter():
    response = controller(to_http_request(request))
    return to_flask_response(response)