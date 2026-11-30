from src.shared.domain.entities.impressora import Impressora

class DeleteImpressoraViewmodel:
    def __init__(self, impressora: Impressora):
        self.id = impressora.id
        self.marca_modelo = impressora.marca_modelo

    def to_dict(self):
        return {
            "id": self.id,
            "marca_modelo": self.marca_modelo,
            "message": "Impressora removida com sucesso",
        }