from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.helpers.solicitacao_serializer import solicitacao_para_dict

class CreateSolicitacaoViewmodel:
    def __init__(self, solicitacao: Solicitacao):
        self.solicitacao = solicitacao

    def to_dict(self):
        return {**solicitacao_para_dict(self.solicitacao),
                "message": "Solicitação criada com sucesso"}
