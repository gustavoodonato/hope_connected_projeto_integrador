from src.shared.domain.entities.solicitacao import Solicitacao


def solicitacao_para_dict(solicitacao: Solicitacao) -> dict:
    arquivo = solicitacao.arquivo_3d
    return {
        "id": solicitacao.id,
        "id_usuario_solicitante": solicitacao.id_usuario_solicitante,
        "id_usuario_destinatario": solicitacao.id_usuario_destinatario,
        "nome_peca": solicitacao.nome_peca,
        "material_requerido": solicitacao.material_requerido,
        "quantidade": solicitacao.quantidade,
        "prioridade": solicitacao.prioridade.value,
        "descricao": solicitacao.descricao,
        # a chave de armazenamento é interna: o arquivo é baixado pela rota /arquivo
        "arquivo_3d": {
            "nome_original": arquivo.nome_original,
            "extensao": arquivo.extensao,
            "tamanho_bytes": arquivo.tamanho_bytes,
        },
        "status": solicitacao.status.value,
        "data_criacao": solicitacao.data_criacao.isoformat(),
    }
