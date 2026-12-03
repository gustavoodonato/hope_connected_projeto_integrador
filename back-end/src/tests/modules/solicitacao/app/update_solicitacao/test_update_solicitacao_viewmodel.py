from src.modules.solicitacao.app.update_solicitacao.update_solicitacao_viewmodel import UpdateSolicitacaoViewmodel
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock

class Test_UpdateSolicitacaoViewmodel:
    def test_to_dict(self):
        result = UpdateSolicitacaoViewmodel(SolicitacaoRepositoryMock().get_solicitacao(1)).to_dict()

        assert result["id"] == 1
        assert result["nome_peca"] == "Prótese de mão"
        assert result["message"] == "Solicitação atualizada com sucesso"
