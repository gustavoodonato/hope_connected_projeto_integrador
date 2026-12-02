"""
Fixture dos testes que usam o MySQL de verdade.

Esses testes SÓ rodam se a variável RUN_DB_TESTS=1 estiver definida.
Eles usam um banco separado, o `hope_connected_test`, que é apagado e
recriado a cada teste a partir dos scripts da pasta database/mysql.
O seu banco `hope_connected` nunca é tocado.

A conexão usa as mesmas variáveis do back-end (MYSQL_HOST, MYSQL_PORT,
MYSQL_USER, MYSQL_PASSWORD).
"""
import os
import re
from pathlib import Path

import pytest

from src.shared.infra.database.mysql_connection import get_mysql_connection

# back-end/src/tests/shared/infra/repositories/conftest.py -> raiz do repositório
PASTA_SQL = Path(__file__).resolve().parents[6] / "database" / "mysql"
BANCO_DE_TESTE = "hope_connected_test"


def _comandos(script: str):
    """Quebra o script SQL em comandos (ignora comentários e respeita aspas)."""
    sem_comentarios = "\n".join(re.sub(r"--.*$", "", linha) for linha in script.splitlines())
    comandos, atual, dentro_de_aspas = [], [], False
    for caractere in sem_comentarios:
        if caractere == "'":
            dentro_de_aspas = not dentro_de_aspas
        if caractere == ";" and not dentro_de_aspas:
            comando = "".join(atual).strip()
            if comando:
                comandos.append(comando)
            atual = []
        else:
            atual.append(caractere)
    resto = "".join(atual).strip()
    if resto:
        comandos.append(resto)
    return comandos


def _recriar_banco_de_teste():
    conexao = get_mysql_connection(com_banco=False)
    try:
        cursor = conexao.cursor()
        for arquivo in ("01_criar_tabelas.sql", "02_dados_exemplo.sql"):
            script = (PASTA_SQL / arquivo).read_text(encoding="utf-8")
            script = re.sub(r"\bhope_connected\b", BANCO_DE_TESTE, script)
            for comando in _comandos(script):
                cursor.execute(comando)
                if cursor.with_rows:
                    cursor.fetchall()
        conexao.commit()
        cursor.close()
    finally:
        conexao.close()


@pytest.fixture
def banco_mysql(monkeypatch):
    if os.environ.get("RUN_DB_TESTS") != "1":
        pytest.skip("testes com MySQL desligados (defina RUN_DB_TESTS=1 para rodar)")
    monkeypatch.setenv("MYSQL_DATABASE", BANCO_DE_TESTE)
    _recriar_banco_de_teste()
    yield BANCO_DE_TESTE
