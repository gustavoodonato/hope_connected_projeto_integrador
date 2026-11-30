from typing import List
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.helpers.solicitacao_serializer import solicitacao_para_dict


class GetAllSolicitacoesViewmodel:
    def __init__(self, solicitacoes: List[Solicitacao]):
        self.solicitacoes = [solicitacao_para_dict(s) for s in solicitacoes]

    def to_dict(self):
        return {
            "solicitacoes": self.solicitacoes,
            "total": len(self.solicitacoes),
            "message": "Solicitações encontradas com sucesso",
        }
