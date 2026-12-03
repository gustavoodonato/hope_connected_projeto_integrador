from flask import request
from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_controller import DeleteSolicitacaoController
from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_usecase import DeleteSolicitacaoUsecase
from src.shared.dependencies import arquivo_storage, solicitacao_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = DeleteSolicitacaoController(DeleteSolicitacaoUsecase(user_repo, solicitacao_repo, arquivo_storage))

def delete_solicitacao_presenter(solicitacao_id):
    response = controller(to_http_request(request, solicitacao_id=solicitacao_id))
    return to_flask_response(response)
