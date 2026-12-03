from src.modules.solicitacao.app.get_all_solicitacao.get_all_solicitacoes_viewmodel import GetAllSolicitacoesViewmodel
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock

class Test_GetAllSolicitacoesViewmodel:
    def test_to_dict(self):
        result = GetAllSolicitacoesViewmodel(SolicitacaoRepositoryMock().solicitacoes).to_dict()

        assert result["total"] == 3
        assert [s["id"] for s in result["solicitacoes"]] == [1, 2, 3]
        assert all(isinstance(s, dict) for s in result["solicitacoes"])
        assert result["message"] == "Solicitações encontradas com sucesso"

    def test_empty(self):
        result = GetAllSolicitacoesViewmodel([]).to_dict()
        assert result["solicitacoes"] == [] and result["total"] == 0
