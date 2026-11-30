import unicodedata
from urllib.parse import quote

from flask import Request, Response, jsonify, make_response

from src.shared.domain.helpers.external_interfaces.external_interface import IResponse
from src.shared.domain.helpers.external_interfaces.http_codes import FileResponse
from src.shared.domain.helpers.external_interfaces.http_models import HttpRequest, UploadedFile


def to_http_request(flask_request: Request, **url_params) -> HttpRequest:
    """Flask request -> HttpRequest. url_params são valores da URL (ex.: user_id).

    Aceita JSON e multipart/form-data. No multipart, os campos de texto viram o body
    e os arquivos ficam em `files` (nome do campo -> UploadedFile)."""
    files = {}
    if flask_request.mimetype == "multipart/form-data":
        body = flask_request.form.to_dict()
        for campo, arquivo in flask_request.files.items():
            files[campo] = UploadedFile(
                filename=arquivo.filename or "",
                content=arquivo.read(),
                content_type=arquivo.mimetype,
            )
    else:
        body = flask_request.get_json(silent=True)

    query_params = {**flask_request.args.to_dict(), **url_params}
    return HttpRequest(
        body=body if isinstance(body, dict) else {},
        headers=dict(flask_request.headers),
        query_params=query_params,
        files=files,
    )


def _content_disposition(filename: str) -> str:
    """attachment com nome ASCII de reserva + nome completo em UTF-8 (RFC 5987), para aceitar acentos e outros alfabetos."""
    reserva = unicodedata.normalize("NFKD", filename).encode("ascii", "ignore").decode()
    reserva = reserva.replace('"', "").replace("\\", "").strip() or "arquivo"
    return f"attachment; filename=\"{reserva}\"; filename*=UTF-8''{quote(filename)}"


def to_flask_response(response: IResponse) -> Response:
    """IResponse -> resposta do Flask."""
    if isinstance(response, FileResponse):
        flask_response = make_response(response.content, response.status_code)
        flask_response.headers["Content-Type"] = response.content_type
        flask_response.headers["Content-Disposition"] = _content_disposition(response.filename)
    elif response.status_code in (204, 304):
        flask_response = make_response("", response.status_code)
    else:
        flask_response = make_response(jsonify(response.body), response.status_code)
    for key, value in response.headers.items():
        flask_response.headers[key] = value
    return flask_response
