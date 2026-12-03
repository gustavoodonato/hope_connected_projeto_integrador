from src.modules.impressora.app.get_impressora.get_impressora_viewmodel import GetImpressoraViewmodel
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum


def impressora():
    return Impressora(
        id=1, id_usuario_fornecedor=456, marca_modelo="Anycubic Photon",
        tecnologia=TecnologiaImpressoraEnum.SLA,
        volume_impressao=VolumeImpressao(x_mm=100, y_mm=100, z_mm=150),
        material_impressao="PLA",)


class Test_GetImpressoraViewmodel:
    def test_to_dict(self):
        result = GetImpressoraViewmodel(impressora()).to_dict()

        assert result["id"] == 1
        assert result["id_usuario_fornecedor"] == 456
        assert result["tecnologia"] == "SLA"
        assert result["status_disponibilidade"] == "Disponível"
        assert result["message"] == "Impressora encontrada com sucesso"

    def test_volume_is_a_plain_dict(self):
        volume = GetImpressoraViewmodel(impressora()).to_dict()["volume_impressao"]
        assert volume == {"x_mm": 100, "y_mm": 100, "z_mm": 150}