from typing import List
from src.shared.domain.entities.impressora import Impressora
from src.shared.helpers.impressora_serializer import impressora_para_dict

class GetAllImpressorasViewmodel:
    def __init__(self, impressoras: List[Impressora]):
        self.impressoras = [impressora_para_dict(i) for i in impressoras]

    def to_dict(self):
        return {
            "impressoras": self.impressoras,
            "total": len(self.impressoras),
            "message": "Impressoras encontradas com sucesso",
        }