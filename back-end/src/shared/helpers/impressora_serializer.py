from src.shared.domain.entities.impressora import Impressora


def impressora_para_dict(impressora: Impressora) -> dict:
    return {
        "id": impressora.id,
        "id_usuario_fornecedor": impressora.id_usuario_fornecedor,
        "marca_modelo": impressora.marca_modelo,
        "tecnologia": impressora.tecnologia.value,
        "volume_impressao": impressora.volume_impressao.model_dump(),
        "material_impressao": impressora.material_impressao,
        "status_disponibilidade": impressora.status_disponibilidade.value,
    }