from src.modules.solicitacao.app.get_solicitacao.get_solicitacao_viewmodel import GetSolicitacaoViewmodel
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock

class Test_GetSolicitacaoViewmodel:
    def test_to_dict(self):
        result = GetSolicitacaoViewmodel(SolicitacaoRepositoryMock().get_solicitacao(2)).to_dict()

        assert result["id"] == 2
        assert result["id_usuario_destinatario"] == 456
        assert result["status"] == "Em Produção"
        assert result["prioridade"] == "Média"
        assert result["arquivo_3d"]["extensao"] == ".3mf"
        assert "chave_armazenamento" not in result["arquivo_3d"]
        assert result["message"] == "Solicitação encontrada com sucesso"
