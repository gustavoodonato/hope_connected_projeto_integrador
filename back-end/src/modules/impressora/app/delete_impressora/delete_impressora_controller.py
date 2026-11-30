from src.modules.impressora.app.delete_impressora.delete_impressora_usecase import DeleteImpressoraUsecase
from src.modules.impressora.app.delete_impressora.delete_impressora_viewmodel import DeleteImpressoraViewmodel
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import BadRequest, Conflict, Forbidden, InternalServerError, NotFound, OK, Unauthorized
from src.shared.helpers.controller_utils import inteiro_obrigatorio, requester_id_obrigatorio
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound

class DeleteImpressoraController:
    def __init__(self, usecase: DeleteImpressoraUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            impressora_id = inteiro_obrigatorio(request.data, "impressora_id")
            requester_id = requester_id_obrigatorio(request.data)

            impressora = self.usecase(impressora_id=impressora_id, requester_id=requester_id)

            return OK(DeleteImpressoraViewmodel(impressora).to_dict())

        except InvalidToken as err:
            return Unauthorized(body=err.message)

        except InvalidTransition as err:
            return Conflict(body=err.message)

        except NoItemsFound as err:
            return NotFound(body=err.message)

        except ForbiddenAction as err:
            return Forbidden(body=err.message)

        except (MissingParameters, WrongTypeParameter, EntityError) as err:
            return BadRequest(body=err.message)

        except Exception as err:
            return InternalServerError(body=str(err))