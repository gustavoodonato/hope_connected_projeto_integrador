from src.shared.domain.entities.impressora import Impressora
from src.shared.helpers.impressora_serializer import impressora_para_dict


class CreateImpressoraViewmodel:
    def __init__(self, impressora: Impressora):
        self.impressora = impressora

    def to_dict(self):
        return {**impressora_para_dict(self.impressora),
                "message": "Impressora cadastrada com sucesso"}