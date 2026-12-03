from datetime import datetime
from src.modules.solicitacao.app.create_solicitacao.create_solicitacao_viewmodel import CreateSolicitacaoViewmodel
from src.shared.domain.entities.arquivo3d import Arquivo3D
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum


def solicitacao():
    return Solicitacao(
        id=7, id_usuario_solicitante=123, id_usuario_destinatario=456, nome_peca="Prótese de mão",
        material_requerido="PLA", quantidade=2, prioridade=PrioridadeSolicitacaoEnum.ALTA,
        descricao="Uso diário",
        arquivo_3d=Arquivo3D(nome_original="p.stl", chave_armazenamento="solicitacoes/123/segredo.stl",
                             extensao="stl", tamanho_bytes=99),
        status=StatusSolicitacaoEnum.EM_PRODUCAO, data_criacao=datetime(2026, 11, 10, 9, 0, 0))


class Test_CreateSolicitacaoViewmodel:
    def test_to_dict(self):
        result = CreateSolicitacaoViewmodel(solicitacao()).to_dict()

        assert result["id"] == 7
        assert result["id_usuario_solicitante"] == 123
        assert result["id_usuario_destinatario"] == 456
        assert result["nome_peca"] == "Prótese de mão"
        assert result["material_requerido"] == "PLA"
        assert result["quantidade"] == 2
        assert result["prioridade"] == "Alta"
        assert result["descricao"] == "Uso diário"
        assert result["status"] == "Em Produção"
        assert result["data_criacao"] == "2026-11-10T09:00:00"
        assert result["message"] == "Solicitação criada com sucesso"

    def test_arquivo_is_a_plain_dict_without_the_storage_key(self):
        arquivo = CreateSolicitacaoViewmodel(solicitacao()).to_dict()["arquivo_3d"]

        assert arquivo == {"nome_original": "p.stl", "extensao": ".stl", "tamanho_bytes": 99}
