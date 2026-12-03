from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_usecase import UpdateSolicitacaoUsecase
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_viewmodel import UpdateSolicitacaoViewmodel
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import BadRequest, Conflict, Forbidden, InternalServerError, NotFound, OK, Unauthorized
from src.shared.helpers.controller_utils import enum_opcional, inteiro_obrigatorio, inteiro_opcional, requester_id_obrigatorio, texto_opcional
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken, InvalidTransition, NoItemsFound

class UpdateSolicitacaoController:
    def __init__(self, usecase: UpdateSolicitacaoUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            print("DATA:", request.data)
            solicitacao_id = inteiro_obrigatorio(request.data, "solicitacao_id")
            requester_id = requester_id_obrigatorio(request.data)
            nome_peca = texto_opcional(request.data, "nome_peca")
            material_requerido = texto_opcional(request.data, "material_requerido")
            quantidade = inteiro_opcional(request.data, "quantidade")
            prioridade = enum_opcional(request.data, "prioridade", PrioridadeSolicitacaoEnum)
            descricao = texto_opcional(request.data, "descricao")
            status = enum_opcional(request.data, "status", StatusSolicitacaoEnum)

            if (nome_peca is None and material_requerido is None and quantidade is None
                    and prioridade is None and descricao is None and status is None):
                raise MissingParameters(
                    "nome_peca, material_requerido, quantidade, prioridade, descricao ou status")

            solicitacao = self.usecase(
                solicitacao_id=solicitacao_id,
                requester_id=requester_id,
                nome_peca=nome_peca,
                material_requerido=material_requerido,
                quantidade=quantidade,
                prioridade=prioridade,
                descricao=descricao,
                status=status,
            )

            return OK(UpdateSolicitacaoViewmodel(solicitacao).to_dict())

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