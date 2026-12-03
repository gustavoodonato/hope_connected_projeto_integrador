from pydantic import ValidationError

from src.modules.impressora.app.update_impressora.update_impressora_usecase import UpdateImpressoraUsecase
from src.modules.impressora.app.update_impressora.update_impressora_viewmodel import UpdateImpressoraViewmodel
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import (
    BadRequest, Conflict, Forbidden, InternalServerError, NotFound, OK, Unauthorized)
from src.shared.helpers.controller_utils import (
    enum_opcional, inteiro_obrigatorio, requester_id_obrigatorio, texto_opcional)
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound


class UpdateImpressoraController:
    def __init__(self, usecase: UpdateImpressoraUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            impressora_id = inteiro_obrigatorio(request.data, "impressora_id")
            requester_id = requester_id_obrigatorio(request.data)

            # só estes cinco campos são lidos: dono e id nunca mudam
            marca_modelo = texto_opcional(request.data, "marca_modelo")
            material_impressao = texto_opcional(request.data, "material_impressao")
            tecnologia = enum_opcional(request.data, "tecnologia", TecnologiaImpressoraEnum)
            status = enum_opcional(request.data, "status_disponibilidade", StatusDisponibilidadeEnum)

            volume = None
            dados_volume = request.data.get("volume_impressao")
            if dados_volume is not None:
                if not isinstance(dados_volume, dict):
                    raise WrongTypeParameter(fieldName="volume_impressao", fieldTypeExpected=dict,
                                             fieldTypeReceived=type(dados_volume))
                volume = VolumeImpressao(**dados_volume)

            if (marca_modelo is None and tecnologia is None and volume is None
                    and material_impressao is None and status is None):
                raise MissingParameters(
                    "marca_modelo, tecnologia, volume_impressao, material_impressao ou status_disponibilidade")

            impressora = self.usecase(
                impressora_id=impressora_id,
                requester_id=requester_id,
                marca_modelo=marca_modelo,
                tecnologia=tecnologia,
                volume_impressao=volume,
                material_impressao=material_impressao,
                status_disponibilidade=status,
            )

            return OK(UpdateImpressoraViewmodel(impressora).to_dict())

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

        except ValidationError:
            return BadRequest(body="volume_impressao inválido")

        except Exception as err:
            return InternalServerError(body=str(err))