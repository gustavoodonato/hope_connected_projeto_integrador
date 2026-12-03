from flask import request
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_controller import CreateSolicitacaoController
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_usecase import CreateSolicitacaoUsecase
from src.shared.dependencies import arquivo_storage, solicitacao_repo, user_repo, impressora_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = CreateSolicitacaoController(CreateSolicitacaoUsecase(user_repo, solicitacao_repo, impressora_repo, arquivo_storage))

def create_solicitacao_presenter():
    response = controller(to_http_request(request))
    return to_flask_response(response)
