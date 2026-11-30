from flask import request
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_controller import UpdateSolicitacaoController
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_usecase import UpdateSolicitacaoUsecase
from src.shared.dependencies import solicitacao_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = UpdateSolicitacaoController(UpdateSolicitacaoUsecase(user_repo, solicitacao_repo))

def update_solicitacao_presenter(solicitacao_id):
    response = controller(to_http_request(request, solicitacao_id=solicitacao_id))
    return to_flask_response(response)
