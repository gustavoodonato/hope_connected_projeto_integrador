from src.modules.solicitacao.app.download_arquivo.download_arquivo_viewmodel import DownloadArquivoViewmodel
from src.shared.domain.entities.arquivo3d import Arquivo3D


class Test_DownloadArquivoViewmodel:
    def test_attributes(self):
        arquivo = Arquivo3D(nome_original="p.stl", chave_armazenamento="a/b.stl", extensao="stl", tamanho_bytes=3)
        viewmodel = DownloadArquivoViewmodel(arquivo, b"abc")

        assert viewmodel.filename == "p.stl"
        assert viewmodel.content == b"abc"
        assert viewmodel.content_type == "application/octet-stream"
