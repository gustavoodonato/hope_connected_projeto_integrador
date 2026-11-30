from src.modules.solicitacao.app.delete_solicitacao.delete_solicitacao_viewmodel import DeleteSolicitacaoViewmodel
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock

class Test_DeleteSolicitacaoViewmodel:
    def test_to_dict(self):
        result = DeleteSolicitacaoViewmodel(SolicitacaoRepositoryMock().get_solicitacao(1)).to_dict()

        assert result == {"id": 1, "nome_peca": "Prótese de mão",
                          "message": "Solicitação removida com sucesso"}
