from flask import request
from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_controller import GetAllSolicitacoesController
from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_usecase import GetAllSolicitacoesUsecase
from src.shared.dependencies import solicitacao_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = GetAllSolicitacoesController(GetAllSolicitacoesUsecase(user_repo, solicitacao_repo))

def get_all_solicitacoes_presenter():
    response = controller(to_http_request(request))
    return to_flask_response(response)
