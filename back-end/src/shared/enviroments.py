import os
from functools import partial

class Enviroments:
    secret_key = os.environ.get("SECRET_KEY", "chave-somente-para-desenvolvimento-local-0000")
    stage = os.environ.get("STAGE", "TEST")
    # pasta onde ficam os arquivos 3D (fora de TEST); em produção deve ser um volume persistente
    arquivos_dir = os.environ.get("ARQUIVOS_DIR", "arquivos_3d")

    @staticmethod
    def get_user_repo():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock
            return UserRepositoryMock
        raise NotImplementedError("Repositório de produção ainda não criado")

    @staticmethod
    def get_impressora_repo():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
            return ImpressoraRepositoryMock
        raise NotImplementedError("Repositório de produção ainda não criado")

    @staticmethod
    def get_solicitacao_repo():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock
            return SolicitacaoRepositoryMock
        raise NotImplementedError("Repositório de produção ainda não criado")

    @staticmethod
    def get_arquivo_storage():
        if Enviroments.stage == "TEST":
            from src.shared.infra.repositories.arquivo_storage_mock import ArquivoStorageMock
            return ArquivoStorageMock
        from src.shared.infra.repositories.arquivo_storage_local import ArquivoStorageLocal
        return partial(ArquivoStorageLocal, Enviroments.arquivos_dir)