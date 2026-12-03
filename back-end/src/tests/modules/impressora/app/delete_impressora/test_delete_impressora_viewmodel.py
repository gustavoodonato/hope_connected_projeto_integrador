from src.modules.impressora.app.delete_impressora.delete_impressora_viewmodel import DeleteImpressoraViewmodel
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum

class Test_DeleteImpressoraViewmodel:
    def test_to_dict(self):
        impressora = Impressora(
            id=7, id_usuario_fornecedor=456, marca_modelo="Prusa MK4",
            tecnologia=TecnologiaImpressoraEnum.FDM,
            volume_impressao=VolumeImpressao(x_mm=250, y_mm=210, z_mm=220),
            material_impressao="PLA",)

        result = DeleteImpressoraViewmodel(impressora).to_dict()

        assert result == {"id": 7, "marca_modelo": "Prusa MK4",
                          "message": "Impressora removida com sucesso"}