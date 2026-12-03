from typing import List, Optional
from src.shared.domain.entities.impressora import Impressora
from src.shared.domain.entities.volume_impressao import VolumeImpressao
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.tecnologia_impressora_enum import TecnologiaImpressoraEnum
from src.shared.domain.repositories.impressora_repository_interface import IImpressoraRepository
from src.shared.helpers.errors.usecase_errors import NoItemsFound
from src.shared.infra.database.mongo_connection import get_mongo_db

# impressoras cadastradas antes do campo existir não têm material no documento
MATERIAL_PADRAO = "A definir"


def _para_documento(impressora: Impressora) -> dict:
    return {
        "_id": impressora.id,  # o número da impressora é o próprio _id do documento
        "id_usuario_fornecedor": impressora.id_usuario_fornecedor,
        "marca_modelo": impressora.marca_modelo,
        "tecnologia": impressora.tecnologia.value,
        "volume_impressao": {
            "x_mm": impressora.volume_impressao.x_mm,
            "y_mm": impressora.volume_impressao.y_mm,
            "z_mm": impressora.volume_impressao.z_mm,
        },
        "material_impressao": impressora.material_impressao,
        "status_disponibilidade": impressora.status_disponibilidade.value,
    }


def _para_impressora(doc: dict) -> Impressora:
    return Impressora(
        id=doc["_id"],
        id_usuario_fornecedor=doc["id_usuario_fornecedor"],
        marca_modelo=doc["marca_modelo"],
        tecnologia=TecnologiaImpressoraEnum(doc["tecnologia"]),
        volume_impressao=VolumeImpressao(**doc["volume_impressao"]),
        material_impressao=doc.get("material_impressao") or MATERIAL_PADRAO,
        status_disponibilidade=StatusDisponibilidadeEnum(doc["status_disponibilidade"]),
    )


def _como_int(valor, campo: str) -> int:
    """As rotas mandam o id como texto; ids que não são número não existem."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise NoItemsFound(campo)


class ImpressoraRepositoryMongo(IImpressoraRepository):
    """
    Guarda as impressoras na coleção `impressoras_3d` do MongoDB.

    O id da impressora é um número (como na entidade). Para gerar o próximo
    número, usamos a coleção `contadores`: cada nova impressora soma 1 ao
    contador, então um número apagado nunca é reaproveitado.
    """

    def __init__(self, db=None):
        self._db = db  # opcional: permite injetar um banco nos testes

    @property
    def _banco(self):
        return self._db if self._db is not None else get_mongo_db()

    @property
    def _impressoras(self):
        return self._banco["impressoras_3d"]

    def _proximo_id(self) -> int:
        from pymongo import ReturnDocument
        contador = self._banco["contadores"].find_one_and_update(
            {"_id": "impressoras_3d"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return int(contador["seq"])

    def create_impressora(self, new_impressora: Impressora) -> Impressora:
        impressora = new_impressora.model_copy(update={"id": self._proximo_id()})
        self._impressoras.insert_one(_para_documento(impressora))
        return impressora

    def get_impressora(self, impressora_id: int) -> Impressora:
        doc = self._impressoras.find_one({"_id": _como_int(impressora_id, "impressora_id")})
        if doc is None:
            raise NoItemsFound("impressora_id")
        return _para_impressora(doc)

    def get_impressoras_by_fornecedor(self, id_usuario_fornecedor: int) -> List[Impressora]:
        try:
            id_ = int(id_usuario_fornecedor)
        except (TypeError, ValueError):
            return []
        docs = self._impressoras.find({"id_usuario_fornecedor": id_}).sort("_id", 1)
        return [_para_impressora(doc) for doc in docs]

    def get_impressoras_disponiveis(self) -> List[Impressora]:
        docs = self._impressoras.find(
            {"status_disponibilidade": StatusDisponibilidadeEnum.DISPONIVEL.value}).sort("_id", 1)
        return [_para_impressora(doc) for doc in docs]

    def update_impressora(
        self,
        impressora_id: int,
        marca_modelo: Optional[str] = None,
        tecnologia: Optional[TecnologiaImpressoraEnum] = None,
        volume_impressao: Optional[VolumeImpressao] = None,
        material_impressao: Optional[str] = None,
        status_disponibilidade: Optional[StatusDisponibilidadeEnum] = None,
    ) -> Impressora:
        atual = self.get_impressora(impressora_id)

        novos_valores = {
            "marca_modelo": marca_modelo,
            "tecnologia": tecnologia,
            "volume_impressao": volume_impressao,
            "material_impressao": material_impressao,
            "status_disponibilidade": status_disponibilidade,
        }
        novos_valores = {k: v for k, v in novos_valores.items() if v is not None}

        # recria a entidade (em vez de model_copy) para validar os novos valores
        nova = Impressora(**{**atual.model_dump(), **novos_valores})

        self._impressoras.replace_one({"_id": nova.id}, _para_documento(nova))
        return nova

    def delete_impressora(self, impressora_id: int) -> Impressora:
        impressora = self.get_impressora(impressora_id)
        self._impressoras.delete_one({"_id": impressora.id})
        return impressora
