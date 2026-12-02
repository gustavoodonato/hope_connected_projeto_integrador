from typing import List, Optional
from src.shared.domain.entities.arquivo3d import Arquivo3D
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, NoItemsFound
from src.shared.infra.database.mysql_connection import mysql_cursor

COLUNAS = ("id, id_usuario_solicitante, id_usuario_destinatario, nome_peca, material_requerido, "
           "quantidade, prioridade, descricao, arquivo_nome_original, arquivo_chave, "
           "arquivo_extensao, arquivo_tamanho_bytes, status, data_criacao")


def _linha_para_solicitacao(linha: dict) -> Solicitacao:
    return Solicitacao(
        id=linha["id"],
        id_usuario_solicitante=linha["id_usuario_solicitante"],
        id_usuario_destinatario=linha["id_usuario_destinatario"],
        nome_peca=linha["nome_peca"],
        material_requerido=linha["material_requerido"],
        quantidade=linha["quantidade"],
        prioridade=PrioridadeSolicitacaoEnum(linha["prioridade"]),
        descricao=linha["descricao"],
        arquivo_3d=Arquivo3D(
            nome_original=linha["arquivo_nome_original"],
            chave_armazenamento=linha["arquivo_chave"],
            extensao=linha["arquivo_extensao"],
            tamanho_bytes=linha["arquivo_tamanho_bytes"],
        ),
        status=StatusSolicitacaoEnum(linha["status"]),
        data_criacao=linha["data_criacao"],
    )


def _como_int(valor, campo: str) -> int:
    """As rotas mandam o id como texto; ids que não são número não existem."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise NoItemsFound(campo)


class SolicitacaoRepositoryMySQL(ISolicitacaoRepository):
    """Guarda as solicitações na tabela `solicitacoes` do MySQL."""

    def _buscar_varias(self, where: str = "", parametros: tuple = ()) -> List[Solicitacao]:
        with mysql_cursor() as cursor:
            cursor.execute(f"SELECT {COLUNAS} FROM solicitacoes {where} ORDER BY id", parametros)
            linhas = cursor.fetchall()
        return [_linha_para_solicitacao(linha) for linha in linhas]

    def create_solicitacao(self, new_solicitacao: Solicitacao) -> Solicitacao:
        s = new_solicitacao
        sql = ("INSERT INTO solicitacoes (id_usuario_solicitante, id_usuario_destinatario, nome_peca, "
               "material_requerido, quantidade, prioridade, descricao, arquivo_nome_original, "
               "arquivo_chave, arquivo_extensao, arquivo_tamanho_bytes, status, data_criacao) "
               "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)")
        valores = (s.id_usuario_solicitante, s.id_usuario_destinatario, s.nome_peca,
                   s.material_requerido, s.quantidade, s.prioridade.value, s.descricao,
                   s.arquivo_3d.nome_original, s.arquivo_3d.chave_armazenamento,
                   s.arquivo_3d.extensao, s.arquivo_3d.tamanho_bytes, s.status.value,
                   s.data_criacao)
        try:
            with mysql_cursor() as cursor:
                cursor.execute(sql, valores)
                novo_id = cursor.lastrowid
        except Exception as err:
            if getattr(err, "errno", None) == 1452:  # usuário não existe
                raise NoItemsFound("id_usuario_solicitante") from err
            raise
        return self.get_solicitacao(novo_id)

    def get_solicitacao(self, solicitacao_id: int) -> Solicitacao:
        encontradas = self._buscar_varias("WHERE id = %s", (_como_int(solicitacao_id, "solicitacao_id"),))
        if not encontradas:
            raise NoItemsFound("solicitacao_id")
        return encontradas[0]

    def get_solicitacoes_by_solicitante(self, id_usuario_solicitante: int) -> List[Solicitacao]:
        try:
            id_ = int(id_usuario_solicitante)
        except (TypeError, ValueError):
            return []
        return self._buscar_varias("WHERE id_usuario_solicitante = %s", (id_,))

    def get_solicitacoes_by_destinatario(self, id_usuario_destinatario: int) -> List[Solicitacao]:
        try:
            id_ = int(id_usuario_destinatario)
        except (TypeError, ValueError):
            return []
        return self._buscar_varias("WHERE id_usuario_destinatario = %s", (id_,))

    def get_solicitacoes_abertas(self) -> List[Solicitacao]:
        return self._buscar_varias("WHERE status = %s", (StatusSolicitacaoEnum.ABERTO.value,))

    def update_solicitacao(
        self,
        solicitacao_id: int,
        nome_peca: Optional[str] = None,
        material_requerido: Optional[str] = None,
        quantidade: Optional[int] = None,
        prioridade: Optional[PrioridadeSolicitacaoEnum] = None,
        descricao: Optional[str] = None,
        status: Optional[StatusSolicitacaoEnum] = None,
        id_usuario_destinatario: Optional[int] = None,
    ) -> Solicitacao:
        atual = self.get_solicitacao(solicitacao_id)

        novos_valores = {
            "nome_peca": nome_peca,
            "material_requerido": material_requerido,
            "quantidade": quantidade,
            "prioridade": prioridade,
            "descricao": descricao,
            "status": status,
            "id_usuario_destinatario": id_usuario_destinatario,
        }
        novos_valores = {k: v for k, v in novos_valores.items() if v is not None}

        # recria a entidade (em vez de model_copy) para validar os novos valores
        nova = Solicitacao(**{**atual.model_dump(), **novos_valores})

        sql = ("UPDATE solicitacoes SET id_usuario_destinatario = %s, nome_peca = %s, "
               "material_requerido = %s, quantidade = %s, prioridade = %s, descricao = %s, "
               "status = %s WHERE id = %s")
        valores = (nova.id_usuario_destinatario, nova.nome_peca, nova.material_requerido,
                   nova.quantidade, nova.prioridade.value, nova.descricao, nova.status.value, nova.id)
        try:
            with mysql_cursor() as cursor:
                cursor.execute(sql, valores)
        except Exception as err:
            if getattr(err, "errno", None) == 1452:  # destinatário não existe
                raise NoItemsFound("id_usuario_destinatario") from err
            raise
        return self.get_solicitacao(nova.id)

    def delete_solicitacao(self, solicitacao_id: int) -> Solicitacao:
        solicitacao = self.get_solicitacao(solicitacao_id)
        try:
            with mysql_cursor() as cursor:
                cursor.execute("DELETE FROM solicitacoes WHERE id = %s", (solicitacao.id,))
        except Exception as err:
            if getattr(err, "errno", None) == 1451:  # já tem atendimento ligado
                raise ForbiddenAction("solicitacao (já tem atendimento vinculado)") from err
            raise
        return solicitacao
