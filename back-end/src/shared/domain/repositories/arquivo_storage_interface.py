from abc import ABC, abstractmethod
from uuid import uuid4


def gerar_chave_armazenamento(id_usuario_solicitante: int, extensao: str) -> str:
    """
    Gera uma chave única. O nome original do arquivo NÃO entra na chave
    (evita colisão e caracteres problemáticos): ele fica só em Arquivo3D.nome_original.
    """
    extensao = extensao.strip().lstrip('.').lower()
    return f"solicitacoes/{id_usuario_solicitante}/{uuid4().hex}.{extensao}"


class IArquivoStorage(ABC):
    @abstractmethod
    def salvar(self, chave: str, conteudo: bytes) -> None:
        """
        Saves the file content under the given key (overwrites if it exists).
        If the key is invalid raise EntityError
        """
        pass

    @abstractmethod
    def obter(self, chave: str) -> bytes:
        """
        Returns the file content.
        If the file is not found raise NoItemsFound
        """
        pass

    @abstractmethod
    def existe(self, chave: str) -> bool:
        pass

    @abstractmethod
    def deletar(self, chave: str) -> None:
        """
        Deletes the file. Does nothing if it does not exist
        """
        pass