from src.modules.impressora.app.update_impressora.update_impressora_viewmodel import UpdateImpressoraViewmodel
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum

class Test_UpdateImpressoraViewmodel:
    def test_to_dict(self):
        impressora = Impressora(
            id=3, id_usuario_fornecedor=456, marca_modelo="Elegoo Mars",
            tecnologia=TecnologiaImpressoraEnum.SLA,
            volume_impressao=VolumeImpressao(x_mm=100, y_mm=100, z_mm=150),
            status_disponibilidade=StatusDisponibilidadeEnum.INATIVA,
            material_impressao="PLA",)

        result = UpdateImpressoraViewmodel(impressora).to_dict()

        assert result["id"] == 3
        assert result["status_disponibilidade"] == "Inativa"
        assert result["volume_impressao"] == {"x_mm": 100, "y_mm": 100, "z_mm": 150}
        assert result["message"] == "Impressora atualizada com sucesso"