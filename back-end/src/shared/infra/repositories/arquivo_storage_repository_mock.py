from typing import Dict
from src.shared.domain.repositories.arquivo_storage_interface import IArquivoStorage
from src.shared.helpers.errors.usecase_errors import NoItemsFound

class ArquivoStorageRepositoryMock(IArquivoStorage):
    arquivos: Dict[str, bytes]

    def __init__(self):
        self.arquivos = {}

    def salvar(self, chave: str, conteudo: bytes) -> None:
        self.arquivos[chave] = conteudo

    def obter(self, chave: str) -> bytes:
        if chave not in self.arquivos:
            raise NoItemsFound("chave_armazenamento")
        return self.arquivos[chave]

    def existe(self, chave: str) -> bool:
        return chave in self.arquivos

    def deletar(self, chave: str) -> None:
        self.arquivos.pop(chave, None)
