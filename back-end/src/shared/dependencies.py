from src.shared.enviroments import Enviroments

user_repo = Enviroments.get_user_repo()()
impressora_repo = Enviroments.get_impressora_repo()()
solicitacao_repo = Enviroments.get_solicitacao_repo()()
arquivo_storage = Enviroments.get_arquivo_storage()()
