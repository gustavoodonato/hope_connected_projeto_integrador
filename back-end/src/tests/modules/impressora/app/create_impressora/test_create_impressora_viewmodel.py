from src.modules.impressora.app.create_impressora.create_impressora_viewmodel import CreateImpressoraViewmodel
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum

def impressora():
    return Impressora(
        id=1, id_usuario_fornecedor=456, marca_modelo="Creality Ender 3 V2",
        tecnologia=TecnologiaImpressoraEnum.FDM,
        volume_impressao=VolumeImpressao(x_mm=220, y_mm=220, z_mm=250),
        status_disponibilidade=StatusDisponibilidadeEnum.EM_USO,
        material_impressao="PLA",)

class Test_CreateImpressoraViewmodel:
    def test_to_dict(self):
        result = CreateImpressoraViewmodel(impressora()).to_dict()

        assert result["id"] == 1
        assert result["id_usuario_fornecedor"] == 456
        assert result["marca_modelo"] == "Creality Ender 3 V2"
        assert result["tecnologia"] == "FDM"
        assert result["status_disponibilidade"] == "Em Uso"
        assert result["message"] == "Impressora cadastrada com sucesso"

    def test_volume_is_a_plain_dict(self):
        volume = CreateImpressoraViewmodel(impressora()).to_dict()["volume_impressao"]

        assert isinstance(volume, dict)
        assert volume == {"x_mm": 220, "y_mm": 220, "z_mm": 250}