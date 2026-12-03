import mongomock
import pytest
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import NoItemsFound
from src.shared.infra.repositories.impressora_repository_mongo import ImpressoraRepositoryMongo


def nova(id_fornecedor=456, marca="Creality Ender 3 V2", tecnologia=TecnologiaImpressoraEnum.FDM,
         volume=(220, 220, 250), status=StatusDisponibilidadeEnum.DISPONIVEL, material="PLA") -> Impressora:
    return Impressora(
        id_usuario_fornecedor=id_fornecedor,
        marca_modelo=marca,
        tecnologia=tecnologia,
        volume_impressao=VolumeImpressao(x_mm=volume[0], y_mm=volume[1], z_mm=volume[2]),
        material_impressao=material,
        status_disponibilidade=status,
    )


@pytest.fixture
def repo():
    """Repositório do Mongo com um banco simulado (mongomock) e as 3 impressoras de exemplo."""
    repositorio = ImpressoraRepositoryMongo(db=mongomock.MongoClient()["teste"])
    repositorio.create_impressora(nova(456, "Creality Ender 3 V2"))
    repositorio.create_impressora(nova(456, "Anycubic Photon Mono X", TecnologiaImpressoraEnum.SLA,
                                       (192, 120, 245), StatusDisponibilidadeEnum.EM_USO))
    repositorio.create_impressora(nova(789, "Bambu Lab P1S", volume=(256, 256, 256)))
    return repositorio


class Test_ImpressoraRepositoryMongo:
    def test_implementa_a_interface(self, repo):
        assert isinstance(repo, IImpressoraRepository)

    def test_create_gera_ids_em_sequencia(self, repo):
        assert [i.id for i in repo.get_impressoras_by_fornecedor(456)] == [1, 2]
        criada = repo.create_impressora(nova(789, "Prusa MK4"))
        assert criada.id == 4

    def test_create_grava_no_formato_do_documento(self, repo):
        doc = repo._impressoras.find_one({"_id": 2})
        assert doc == {
            "_id": 2,
            "id_usuario_fornecedor": 456,
            "marca_modelo": "Anycubic Photon Mono X",
            "tecnologia": "SLA",
            "volume_impressao": {"x_mm": 192, "y_mm": 120, "z_mm": 245},
            "material_impressao": "PLA",
            "status_disponibilidade": "Em Uso",
        }

    def test_get_impressora(self, repo):
        impressora = repo.get_impressora(1)
        assert impressora.id == 1
        assert impressora.id_usuario_fornecedor == 456
        assert impressora.marca_modelo == "Creality Ender 3 V2"
        assert impressora.tecnologia == TecnologiaImpressoraEnum.FDM
        assert impressora.volume_impressao.x_mm == 220
        assert impressora.status_disponibilidade == StatusDisponibilidadeEnum.DISPONIVEL

    def test_get_impressora_aceita_id_como_texto(self, repo):
        assert repo.get_impressora("3").marca_modelo == "Bambu Lab P1S"

    @pytest.mark.parametrize("id_invalido", [999, "abc", None, "1; drop"])
    def test_get_impressora_nao_encontrada(self, repo, id_invalido):
        with pytest.raises(NoItemsFound):
            repo.get_impressora(id_invalido)

    def test_get_impressoras_by_fornecedor(self, repo):
        assert [i.id for i in repo.get_impressoras_by_fornecedor(456)] == [1, 2]
        assert [i.id for i in repo.get_impressoras_by_fornecedor("789")] == [3]

    @pytest.mark.parametrize("id_fornecedor", [999, "abc", None])
    def test_get_impressoras_by_fornecedor_sem_resultado(self, repo, id_fornecedor):
        assert repo.get_impressoras_by_fornecedor(id_fornecedor) == []

    def test_get_impressoras_disponiveis(self, repo):
        assert [i.id for i in repo.get_impressoras_disponiveis()] == [1, 3]

    def test_update_status(self, repo):
        atualizada = repo.update_impressora(1, status_disponibilidade=StatusDisponibilidadeEnum.INATIVA)
        assert atualizada.status_disponibilidade == StatusDisponibilidadeEnum.INATIVA
        assert repo.get_impressora(1).status_disponibilidade == StatusDisponibilidadeEnum.INATIVA
        assert [i.id for i in repo.get_impressoras_disponiveis()] == [3]

    def test_update_mantem_o_que_nao_foi_informado(self, repo):
        atualizada = repo.update_impressora(1, marca_modelo="Creality Ender 3 S1")
        assert atualizada.marca_modelo == "Creality Ender 3 S1"
        assert atualizada.id_usuario_fornecedor == 456
        assert atualizada.tecnologia == TecnologiaImpressoraEnum.FDM
        assert atualizada.volume_impressao.x_mm == 220
        assert atualizada.status_disponibilidade == StatusDisponibilidadeEnum.DISPONIVEL

    def test_update_todos_os_campos(self, repo):
        atualizada = repo.update_impressora(
            1,
            marca_modelo="Elegoo Saturn",
            tecnologia=TecnologiaImpressoraEnum.SLA,
            volume_impressao=VolumeImpressao(x_mm=218, y_mm=123, z_mm=250),
            status_disponibilidade=StatusDisponibilidadeEnum.EM_USO,
        )
        salva = repo.get_impressora(1)
        assert salva == atualizada
        assert salva.tecnologia == TecnologiaImpressoraEnum.SLA
        assert salva.volume_impressao.y_mm == 123
        assert salva.id_usuario_fornecedor == 456

    def test_update_nao_encontrada(self, repo):
        with pytest.raises(NoItemsFound):
            repo.update_impressora(999, marca_modelo="Qualquer")

    def test_update_valor_invalido_mantem_o_original(self, repo):
        with pytest.raises(EntityError):
            repo.update_impressora(1, marca_modelo="   ")
        assert repo.get_impressora(1).marca_modelo == "Creality Ender 3 V2"

    def test_delete(self, repo):
        removida = repo.delete_impressora(1)
        assert removida.id == 1
        assert removida.marca_modelo == "Creality Ender 3 V2"
        with pytest.raises(NoItemsFound):
            repo.get_impressora(1)
        assert [i.id for i in repo.get_impressoras_disponiveis()] == [3]

    def test_delete_nao_encontrada(self, repo):
        with pytest.raises(NoItemsFound):
            repo.delete_impressora(999)

    def test_numero_apagado_nunca_e_reaproveitado(self, repo):
        repo.delete_impressora(3)
        assert repo.create_impressora(nova(789, "Nova")).id == 4

    def test_documento_antigo_sem_material_vira_a_definir(self, repo):
        repo._impressoras.update_one({"_id": 1}, {"$unset": {"material_impressao": ""}})
        assert repo.get_impressora(1).material_impressao == "A definir"

    def test_update_do_material(self, repo):
        assert repo.update_impressora(1, material_impressao="PETG").material_impressao == "PETG"
        assert repo.get_impressora(1).material_impressao == "PETG"
