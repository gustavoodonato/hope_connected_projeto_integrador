from src.shared.domain.helpers.external_interfaces.http_models import UploadedFile
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.usecase_errors import InvalidToken
from src.shared.helpers.token_handler import TokenHandler
from src.shared.helpers.errors.domain_errors import EntityError
from typing import Optional

def texto_obrigatorio(data: dict, campo: str) -> str:
    valor = data.get(campo)
    if valor is None:
        raise MissingParameters(campo)
    if not isinstance(valor, str):
        raise WrongTypeParameter(fieldName=campo, fieldTypeExpected=str,
                                 fieldTypeReceived=type(valor))
    if valor.strip() == "":
        raise MissingParameters(campo)
    return valor

def inteiro_obrigatorio(data: dict, campo: str) -> int:
    valor = data.get(campo)
    if valor is None:
        raise MissingParameters(campo)
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise WrongTypeParameter(fieldName=campo, fieldTypeExpected=int,
                                 fieldTypeReceived=type(valor))


def requester_id_obrigatorio(data: dict) -> int:
    """Lê o id de quem pede, de dentro do token (cabeçalho Authorization: Bearer <token>)."""
    autorizacao = None
    for chave, valor in data.items():                 # nomes de cabeçalho não diferenciam maiúsculas
        if isinstance(chave, str) and chave.lower() == "authorization":
            autorizacao = valor
            break

    if not isinstance(autorizacao, str):
        raise InvalidToken()

    partes = autorizacao.split(" ")
    if len(partes) != 2 or partes[0].lower() != "bearer" or not partes[1]:
        raise InvalidToken()

    return TokenHandler.decode(partes[1])

def dict_obrigatorio(data: dict, campo: str) -> dict:
    valor = data.get(campo)
    if valor is None:
        raise MissingParameters(campo)
    if not isinstance(valor, dict):
        raise WrongTypeParameter(fieldName=campo, fieldTypeExpected=dict,
                                 fieldTypeReceived=type(valor))
    return valor


def enum_obrigatorio(data: dict, campo: str, enum_cls):
    valor = texto_obrigatorio(data, campo)
    try:
        return enum_cls(valor)
    except ValueError:
        raise EntityError(campo)

def texto_opcional(data: dict, campo: str) -> Optional[str]:
    valor = data.get(campo)
    if valor is None:
        return None
    if not isinstance(valor, str):
        raise WrongTypeParameter(fieldName=campo, fieldTypeExpected=str,
                                 fieldTypeReceived=type(valor))
    if valor.strip() == "":
        raise EntityError(campo)
    return valor


def enum_opcional(data: dict, campo: str, enum_cls):
    if data.get(campo) is None:
        return None
    return enum_obrigatorio(data, campo, enum_cls)


def inteiro_opcional(data: dict, campo: str) -> Optional[int]:
    if data.get(campo) is None:
        return None
    return inteiro_obrigatorio(data, campo)


def arquivo_obrigatorio(files: dict, campo: str) -> UploadedFile:
    """Lê um arquivo enviado em multipart/form-data."""
    arquivo = files.get(campo) if files else None
    if arquivo is None or not arquivo.filename:
        raise MissingParameters(campo)
    return arquivo
