from pydantic import ValidationError
from src.modules.impressora.app.create_impressora.create_impressora_usecase import CreateImpressoraUsecase
from src.modules.impressora.app.create_impressora.create_impressora_viewmodel import CreateImpressoraViewmodel
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.enums.material_impressao_enum import MaterialImpressaoEnum
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import BadRequest, Created, Forbidden, InternalServerError, Unauthorized
from src.shared.helpers.controller_utils import dict_obrigatorio, enum_obrigatorio, requester_id_obrigatorio, texto_obrigatorio
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken

class CreateImpressoraController:
    def __init__(self, usecase: CreateImpressoraUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            requester_id = requester_id_obrigatorio(request.data)
            marca_modelo = texto_obrigatorio(request.data, "marca_modelo")
            tecnologia = enum_obrigatorio(request.data, "tecnologia", TecnologiaImpressoraEnum)
            material = enum_obrigatorio(request.data, "material", MaterialImpressaoEnum)
            volume_impressao = VolumeImpressao(**dict_obrigatorio(request.data, "volume_impressao"))

            impressora = self.usecase(
                requester_id=requester_id,
                marca_modelo=marca_modelo,
                tecnologia=tecnologia,
                material=material,
                volume_impressao=volume_impressao,
            )

            return Created(CreateImpressoraViewmodel(impressora).to_dict())

        except InvalidToken as err:
            return Unauthorized(body=err.message)

        except ForbiddenAction as err:
            return Forbidden(body=err.message)

        except (MissingParameters, WrongTypeParameter, EntityError) as err:
            return BadRequest(body=err.message)

        except ValidationError:
            return BadRequest(body="volume_impressao inválido")

        except Exception as err:
            return InternalServerError(body=str(err))