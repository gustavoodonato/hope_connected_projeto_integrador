from flask import request
from src.modules.impressora.app.delete_impressora.delete_impressora_controller import DeleteImpressoraController
from src.modules.impressora.app.delete_impressora.delete_impressora_usecase import DeleteImpressoraUsecase
from src.shared.dependencies import impressora_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = DeleteImpressoraController(DeleteImpressoraUsecase(user_repo, impressora_repo))

def delete_impressora_presenter(impressora_id):
    response = controller(to_http_request(request, impressora_id=impressora_id))
    return to_flask_response(response)