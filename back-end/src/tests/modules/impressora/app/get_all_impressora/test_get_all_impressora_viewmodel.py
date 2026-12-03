from src.modules.impressora.app.get_all_impressora.get_all_impressoras_viewmodel import GetAllImpressorasViewmodel
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum

def impressora(id_, nome):
    return Impressora(
        id=id_, id_usuario_fornecedor=456, marca_modelo=nome,
        tecnologia=TecnologiaImpressoraEnum.SLA,
        volume_impressao=VolumeImpressao(x_mm=100, y_mm=100, z_mm=150),
        material_impressao="PLA",)

class Test_GetAllImpressorasViewmodel:
    def test_to_dict(self):
        result = GetAllImpressorasViewmodel([impressora(1, "Anycubic"), impressora(2, "Elegoo")]).to_dict()

        assert result["total"] == 2
        assert result["impressoras"][0]["marca_modelo"] == "Anycubic"
        assert result["impressoras"][1]["tecnologia"] == "SLA"
        assert isinstance(result["impressoras"][0]["volume_impressao"], dict)

    def test_empty_list(self):
        result = GetAllImpressorasViewmodel([]).to_dict()

        assert result["impressoras"] == []
        assert result["total"] == 0