from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_usecase import CreateSolicitacaoUsecase
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_viewmodel import CreateSolicitacaoViewmodel
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import BadRequest, Created, Forbidden, InternalServerError, Unauthorized
from src.shared.helpers.controller_utils import arquivo_obrigatorio, enum_opcional, inteiro_opcional, requester_id_obrigatorio, texto_obrigatorio, texto_opcional
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, InvalidToken


class CreateSolicitacaoController:
    def __init__(self, usecase: CreateSolicitacaoUsecase):
        self.usecase = usecase

    def __call__(self, request: IRequest) -> IResponse:
        try:
            requester_id = requester_id_obrigatorio(request.data)
            nome_peca = texto_obrigatorio(request.data, "nome_peca")
            material_requerido = texto_opcional(request.data, "material_requerido")
            quantidade = inteiro_opcional(request.data, "quantidade")
            prioridade = enum_opcional(request.data, "prioridade", PrioridadeSolicitacaoEnum)
            descricao = texto_opcional(request.data, "descricao")
            arquivo = arquivo_obrigatorio(request.files, "arquivo_3d")
            id_impressora = inteiro_opcional(request.data, "id_impressora")

            solicitacao = self.usecase(
                requester_id=requester_id,
                nome_peca=nome_peca,
                material_requerido=material_requerido,
                nome_arquivo=arquivo.filename,
                conteudo_arquivo=arquivo.content,
                quantidade=quantidade if quantidade is not None else 1,
                prioridade=prioridade if prioridade is not None else PrioridadeSolicitacaoEnum.MEDIA,
                descricao=descricao,
                id_impressora=id_impressora
            )

            return Created(CreateSolicitacaoViewmodel(solicitacao).to_dict())

        except InvalidToken as err:
            return Unauthorized(body=err.message)

        except ForbiddenAction as err:
            return Forbidden(body=err.message)

        except (MissingParameters, WrongTypeParameter, EntityError) as err:
            return BadRequest(body=err.message)

        except Exception as err:
            return InternalServerError(body=str(err))
