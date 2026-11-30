from src.modules.impressora.app.get_all_impressora.get_all_impressoras_usecase import GetAllImpressorasUsecase
from src.modules.impressora.app.get_all_impressora.get_all_impressoras_viewmodel import GetAllImpressorasViewmodel
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import (
    BadRequest, Forbidden, InternalServerError, OK, Unauthorized)
from src.shared.helpers.controller_utils import inteiro_obrigatorio, requester_id_obrigatorio
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken


class GetAllImpressorasController:
    def __init__(self, usecase: GetAllImpressorasUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            requester_id = requester_id_obrigatorio(request.data)

            fornecedor_id = None
            if request.data.get("fornecedor_id") is not None:
                fornecedor_id = inteiro_obrigatorio(request.data, "fornecedor_id")

            impressoras = self.usecase(requester_id=requester_id, fornecedor_id=fornecedor_id)

            return OK(GetAllImpressorasViewmodel(impressoras).to_dict())

        except InvalidToken as err:
            return Unauthorized(body=err.message)

        except ForbiddenAction as err:
            return Forbidden(body=err.message)

        except (MissingParameters, WrongTypeParameter, EntityError) as err:
            return BadRequest(body=err.message)

        except Exception as err:
            return InternalServerError(body=str(err))