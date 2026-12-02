from typing import List
from src.shared.domain.entities.adress import Adress
from src.shared.domain.entities.user import User
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import DuplicatedItem, ForbiddenAction, NoItemsFound
from src.shared.infra.database.mysql_connection import mysql_cursor

COLUNAS = ("id, nome, email, senha_hash, phone, role, "
           "cep, logradouro, numero, complemento, bairro, cidade, estado")


def _linha_para_user(linha: dict) -> User:
    endereco = None
    if linha["cep"] is not None:
        endereco = Adress(
            cep=linha["cep"],
            logradouro=linha["logradouro"],
            numero=linha["numero"],
            complemento=linha["complemento"],
            bairro=linha["bairro"],
            cidade=linha["cidade"],
            estado=linha["estado"],
        )
    return User(
        id=linha["id"],
        nome=linha["nome"],
        email=linha["email"],
        senha_hash=linha["senha_hash"],
        phone=linha["phone"],
        endereco=endereco,
        role=RoleEnum(linha["role"]),
    )


def _valores_endereco(user: User) -> tuple:
    e = user.endereco
    if e is None:
        return (None, None, None, None, None, None, None)
    return (e.cep, e.logradouro, e.numero, e.complemento, e.bairro, e.cidade, e.estado)


class UserRepositoryMySQL(IUserRepository):
    """Guarda os usuários na tabela `usuarios` do MySQL."""

    def create_user(self, new_user: User) -> User:
        sql = ("INSERT INTO usuarios (nome, email, senha_hash, phone, role, "
               "cep, logradouro, numero, complemento, bairro, cidade, estado) "
               "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)")
        valores = (new_user.nome, str(new_user.email), new_user.senha_hash, new_user.phone,
                   new_user.role.value) + _valores_endereco(new_user)
        try:
            with mysql_cursor() as cursor:
                cursor.execute(sql, valores)
                novo_id = cursor.lastrowid
        except Exception as err:
            if getattr(err, "errno", None) == 1062:  # e-mail repetido
                raise DuplicatedItem("email") from err
            raise
        return self.get_user(novo_id)

    def get_user(self, user_id: int) -> User:
        with mysql_cursor() as cursor:
            cursor.execute(f"SELECT {COLUNAS} FROM usuarios WHERE id = %s", (_como_int(user_id, "user_id"),))
            linha = cursor.fetchone()
        if linha is None:
            raise NoItemsFound("user_id")
        return _linha_para_user(linha)

    def get_user_by_email(self, email: str) -> User:
        with mysql_cursor() as cursor:
            cursor.execute(f"SELECT {COLUNAS} FROM usuarios WHERE email = %s", (email,))
            linha = cursor.fetchone()
        if linha is None:
            raise NoItemsFound("email")
        return _linha_para_user(linha)

    def get_all_users(self) -> List[User]:
        with mysql_cursor() as cursor:
            cursor.execute(f"SELECT {COLUNAS} FROM usuarios ORDER BY id")
            linhas = cursor.fetchall()
        return [_linha_para_user(linha) for linha in linhas]

    def update_user(self, user: User) -> User:
        self.get_user(user.id)  # levanta NoItemsFound se não existir
        sql = ("UPDATE usuarios SET nome = %s, email = %s, senha_hash = %s, phone = %s, role = %s, "
               "cep = %s, logradouro = %s, numero = %s, complemento = %s, bairro = %s, "
               "cidade = %s, estado = %s WHERE id = %s")
        valores = (user.nome, str(user.email), user.senha_hash, user.phone,
                   user.role.value) + _valores_endereco(user) + (user.id,)
        try:
            with mysql_cursor() as cursor:
                cursor.execute(sql, valores)
        except Exception as err:
            if getattr(err, "errno", None) == 1062:
                raise DuplicatedItem("email") from err
            raise
        return self.get_user(user.id)

    def delete_user(self, user_id: int) -> User:
        user = self.get_user(user_id)  # levanta NoItemsFound se não existir
        try:
            with mysql_cursor() as cursor:
                cursor.execute("DELETE FROM usuarios WHERE id = %s", (user.id,))
        except Exception as err:
            if getattr(err, "errno", None) == 1451:  # ainda tem solicitações ligadas
                raise ForbiddenAction("user (existem solicitações vinculadas)") from err
            raise
        return user


def _como_int(valor, campo: str) -> int:
    """As rotas mandam o id como texto; ids que não são número não existem."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise NoItemsFound(campo)
