from pathlib import Path
from src.shared.domain.repositories.arquivo_storage_interface import IArquivoStorage
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import NoItemsFound


class ArquivoStorageLocal(IArquivoStorage):
    """
    Guarda os arquivos em disco, dentro de base_dir (ex: variável de ambiente ARQUIVOS_DIR).
    Em produção, base_dir precisa apontar para um volume persistente.
    """

    def __init__(self, base_dir: str | Path):
        self.base_dir = Path(base_dir).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _caminho(self, chave: str) -> Path:
        caminho = (self.base_dir / chave).resolve()
        # impede path traversal (ex: "../../etc/passwd")
        if caminho == self.base_dir or not caminho.is_relative_to(self.base_dir):
            raise EntityError("chave_armazenamento")
        return caminho

    def salvar(self, chave: str, conteudo: bytes) -> None:
        caminho = self._caminho(chave)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(conteudo)

    def obter(self, chave: str) -> bytes:
        caminho = self._caminho(chave)
        if not caminho.is_file():
            raise NoItemsFound("chave_armazenamento")
        return caminho.read_bytes()

    def existe(self, chave: str) -> bool:
        return self._caminho(chave).is_file()

    def deletar(self, chave: str) -> None:
        caminho = self._caminho(chave)
        if caminho.is_file():
            caminho.unlink()