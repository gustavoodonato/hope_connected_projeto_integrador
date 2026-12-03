"""
Conexão com o MySQL.

Os dados de conexão vêm de variáveis de ambiente (nada de senha no código):
    MYSQL_HOST      (padrão: localhost)
    MYSQL_PORT      (padrão: 3306)
    MYSQL_USER      (padrão: root)
    MYSQL_PASSWORD  (padrão: vazio)
    MYSQL_DATABASE  (padrão: hope_connected)

A biblioteca mysql-connector-python só é importada quando alguém realmente
conecta, então importar este arquivo nunca falha (útil no modo TEST).
"""
import os
from contextlib import contextmanager


def get_mysql_connection(com_banco: bool = True):
    import mysql.connector

    parametros = dict(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        port=int(os.environ.get("MYSQL_PORT", "3306")),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", ""),
        charset="utf8mb4",
        use_pure=True,
    )
    if com_banco:
        parametros["database"] = os.environ.get("MYSQL_DATABASE", "hope_connected")
    return mysql.connector.connect(**parametros)


@contextmanager
def mysql_cursor():
    """
    Abre uma conexão, entrega um cursor que devolve dicionários
    (coluna -> valor), confirma (commit) no final e fecha tudo.
    Se der erro no meio, desfaz (rollback) e repete o erro.
    """
    conexao = get_mysql_connection()
    try:
        cursor = conexao.cursor(dictionary=True)
        try:
            yield cursor
            conexao.commit()
        except Exception:
            conexao.rollback()
            raise
        finally:
            cursor.close()
    finally:
        conexao.close()
