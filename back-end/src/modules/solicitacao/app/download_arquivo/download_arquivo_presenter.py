from flask import request
from src.modules.solicitacao.app.download_arquivo.download_arquivo_controller import DownloadArquivoController
from src.modules.solicitacao.app.download_arquivo.download_arquivo_usecase import DownloadArquivoUsecase
from src.shared.dependencies import arquivo_storage, solicitacao_repo, user_repo
from src.shared.domain.helpers.external_interfaces.flask_adapter import to_flask_response, to_http_request

controller = DownloadArquivoController(DownloadArquivoUsecase(user_repo, solicitacao_repo, arquivo_storage))

def download_arquivo_presenter(solicitacao_id):
    response = controller(to_http_request(request, solicitacao_id=solicitacao_id))
    return to_flask_response(response)
