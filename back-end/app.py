from flask import Flask
from flask_cors import CORS
from src.modules.user.app.login.login_presenter import login_presenter
from src.modules.user.app.create_user.create_user_presenter import create_user_presenter
from src.modules.user.app.get_user.get_user_presenter import get_user_presenter
from src.modules.user.app.get_all_users.get_all_users_presenter import get_all_users_presenter
from src.modules.user.app.update_user.update_user_presenter import update_user_presenter
from src.modules.user.app.delete_user.delete_user_presenter import delete_user_presenter

from src.modules.impressora.app.create_impressora.create_impressora_presenter import create_impressora_presenter
from src.modules.impressora.app.get_all_impressora.get_all_impressoras_presenter import get_all_impressoras_presenter
from src.modules.impressora.app.get_impressora.get_impressora_presenter import get_impressora_presenter
from src.modules.impressora.app.update_impressora.update_impressora_presenter import update_impressora_presenter
from src.modules.impressora.app.delete_impressora.delete_impressora_presenter import delete_impressora_presenter

from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_presenter import create_solicitacao_presenter
from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_presenter import get_all_solicitacoes_presenter
from src.modules.solicitacao.app.get_solicitacao.get_solicitacao_presenter import get_solicitacao_presenter
from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_presenter import update_solicitacao_presenter
from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_presenter import delete_solicitacao_presenter
from src.modules.solicitacao.app.download_arquivo.download_arquivo_presenter import download_arquivo_presenter
from src.shared.domain.entities.arquivo3d import TAMANHO_MAXIMO_BYTES

app = Flask(__name__)
app.json.sort_keys = False
app.config["MAX_CONTENT_LENGTH"] = TAMANHO_MAXIMO_BYTES + 1024 * 1024

CORS(app, expose_headers=["Content-Disposition"])

app.add_url_rule("/users", "create_user", create_user_presenter, methods=["POST"])
app.add_url_rule("/users/<user_id>", "get_user", get_user_presenter, methods=["GET"])
app.add_url_rule("/users", "get_all_users", get_all_users_presenter, methods=["GET"])
app.add_url_rule("/users/<user_id>", "update_user", update_user_presenter, methods=["PUT", "PATCH"])
app.add_url_rule("/users/<user_id>", "delete_user", delete_user_presenter, methods=["DELETE"])
app.add_url_rule("/login", "login", login_presenter, methods=["POST"])

app.add_url_rule("/impressoras", "create_impressora", create_impressora_presenter, methods=["POST"])
app.add_url_rule("/impressoras", "get_all_impressoras", get_all_impressoras_presenter, methods=["GET"])
app.add_url_rule("/impressoras/<impressora_id>", "get_impressora", get_impressora_presenter, methods=["GET"])
app.add_url_rule("/impressoras/<impressora_id>", "update_impressora", update_impressora_presenter, methods=["PUT", "PATCH"])
app.add_url_rule("/impressoras/<impressora_id>", "delete_impressora", delete_impressora_presenter, methods=["DELETE"])

app.add_url_rule("/solicitacoes", "create_solicitacao", create_solicitacao_presenter, methods=["POST"])
app.add_url_rule("/solicitacoes", "get_all_solicitacoes", get_all_solicitacoes_presenter, methods=["GET"])
app.add_url_rule("/solicitacoes/<solicitacao_id>", "get_solicitacao", get_solicitacao_presenter, methods=["GET"])
app.add_url_rule("/solicitacoes/<solicitacao_id>", "update_solicitacao", update_solicitacao_presenter, methods=["PUT", "PATCH"])
app.add_url_rule("/solicitacoes/<solicitacao_id>", "delete_solicitacao", delete_solicitacao_presenter, methods=["DELETE"])
app.add_url_rule("/solicitacoes/<solicitacao_id>/arquivo", "download_arquivo", download_arquivo_presenter, methods=["GET"])

if __name__ == "__main__":
    app.run(debug=True)