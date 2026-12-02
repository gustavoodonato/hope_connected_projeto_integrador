import os
from functools import partial

class Enviroments:
    secret_key = os.environ.get("SECRET_KEY", "chave-somente-para-desenvolvimento-local-0000")
    # STAGE decide quais repositórios as rotas usam:
    #   TEST      -> mocks (dados na memória; é o padrão)
    #   DEV, PROD -> bancos de verdade (MySQL e MongoDB, configurados por variáveis de ambiente)
    stage = os.environ.get("STAGE", "TEST")
    stages_com_banco = ("DEV", "PROD")
    arquivos_dir = os.environ.get("ARQUIVOS_DIR", "arquivos_3d")

    @staticmethod
    def get_user_repo():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock
            return UserRepositoryMock
        if Enviroments.stage in Enviroments.stages_com_banco:
            from src.shared.infra.repositories.user_repository_mysql import UserRepositoryMySQL
            return UserRepositoryMySQL
        raise NotImplementedError(f"STAGE inválido: {Enviroments.stage}. Use TEST, DEV ou PROD.")

    @staticmethod
    def get_impressora_repo():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
            return ImpressoraRepositoryMock
        if Enviroments.stage in Enviroments.stages_com_banco:
            from src.shared.infra.repositories.impressora_repository_mongo import ImpressoraRepositoryMongo
            return ImpressoraRepositoryMongo
        raise NotImplementedError(f"STAGE inválido: {Enviroments.stage}. Use TEST, DEV ou PROD.")

    @staticmethod
    def get_solicitacao_repo():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock
            return SolicitacaoRepositoryMock
        if Enviroments.stage in Enviroments.stages_com_banco:
            from src.shared.infra.repositories.solicitacao_repository_mysql import SolicitacaoRepositoryMySQL
            return SolicitacaoRepositoryMySQL
        raise NotImplementedError(f"STAGE inválido: {Enviroments.stage}. Use TEST, DEV ou PROD.")

    @staticmethod
    def get_arquivo_storage():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.arquivo_storage_repository_mock import ArquivoStorageRepositoryMock
            return ArquivoStorageRepositoryMock
        from src.shared.infra.repositories.arquivo_storage_local import ArquivoStorageLocal
        return partial(ArquivoStorageLocal, Enviroments.arquivos_dir)