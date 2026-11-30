from src.shared.domain.entities.solicitacao import Solicitacao

class DeleteSolicitacaoViewmodel:
    def __init__(self, solicitacao: Solicitacao):
        self.id = solicitacao.id
        self.nome_peca = solicitacao.nome_peca

    def to_dict(self):
        return {
            "id": self.id,
            "nome_peca": self.nome_peca,
            "message": "Solicitação removida com sucesso",
        }
