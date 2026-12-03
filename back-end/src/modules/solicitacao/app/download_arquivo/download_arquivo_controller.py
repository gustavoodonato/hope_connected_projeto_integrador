from src.modules.solicitacao.app.download_arquivo.download_arquivo_usecase import DownloadArquivoUsecase
from src.modules.solicitacao.app.download_arquivo.download_arquivo_viewmodel import DownloadArquivoViewmodel
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import (
    BadRequest, FileResponse, Forbidden, InternalServerError, NotFound, Unauthorized)
from src.shared.helpers.controller_utils import inteiro_obrigatorio, requester_id_obrigatorio
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, NoItemsFound


class DownloadArquivoController:
    def __init__(self, usecase: DownloadArquivoUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            solicitacao_id = inteiro_obrigatorio(request.data, "solicitacao_id")
            requester_id = requester_id_obrigatorio(request.data)

            arquivo, conteudo = self.usecase(solicitacao_id=solicitacao_id, requester_id=requester_id)

            viewmodel = DownloadArquivoViewmodel(arquivo, conteudo)
            return FileResponse(viewmodel.content, viewmodel.filename, viewmodel.content_type)

        except InvalidToken as err:
            return Unauthorized(body=err.message)

        except NoItemsFound as err:
            return NotFound(body=err.message)

        except ForbiddenAction as err:
            return Forbidden(body=err.message)

        except (MissingParameters, WrongTypeParameter, EntityError) as err:
            return BadRequest(body=err.message)

        except Exception as err:
            return InternalServerError(body=str(err))
