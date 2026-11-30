from src.shared.domain.entities.arquivo3d import Arquivo3D

class DownloadArquivoViewmodel:
    def __init__(self, arquivo: Arquivo3D, conteudo: bytes):
        self.filename = arquivo.nome_original
        self.content = conteudo
        self.content_type = "application/octet-stream"
