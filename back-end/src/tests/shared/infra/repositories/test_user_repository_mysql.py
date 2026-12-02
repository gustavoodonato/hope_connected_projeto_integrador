import pytest
from src.shared.domain.entities.adress import Adress
from src.shared.domain.entities.user import User
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.usecase_errors import DuplicatedItem, ForbiddenAction, NoItemsFound
from src.shared.infra.repositories.user_repository_mysql import UserRepositoryMySQL


def endereco(cidade="São Paulo", complemento=None) -> Adress:
    return Adress(cep="01001-000", logradouro="Praça da Sé", numero="10", complemento=complemento,
                  bairro="Sé", cidade=cidade, estado="sp")


def novo_fornecedor(email="novo@exemplo.com", nome="João D'Ávila") -> User:
    return User(nome=nome, email=email, senha_hash="hash", phone="11999990000",
                endereco=endereco(), role=RoleEnum.FORNECEDOR)


@pytest.fixture
def repo(banco_mysql):
    return UserRepositoryMySQL()


class Test_UserRepositoryMySQL:
    def test_implementa_a_interface(self, repo):
        assert isinstance(repo, IUserRepository)

    def test_get_user_aacd_sem_endereco(self, repo):
        user = repo.get_user(123)
        assert user.id == 123
        assert user.nome == "Murilo"
        assert user.email == "muriloso123@gmail.com"
        assert user.role == RoleEnum.AACD
        assert user.phone is None
        assert user.endereco is None

    def test_get_user_fornecedor_com_endereco(self, repo):
        user = repo.get_user(456)
        assert user.role == RoleEnum.FORNECEDOR
        assert user.phone == "55444446666"
        assert user.endereco.cep == "00111222"
        assert user.endereco.cidade == "São Caetano do Sul"
        assert user.endereco.estado == "SP"
        assert user.endereco.complemento is None

    def test_get_user_aceita_id_como_texto(self, repo):
        assert repo.get_user("789").nome == "Julio"

    @pytest.mark.parametrize("id_invalido", [999, "abc", None])
    def test_get_user_nao_encontrado(self, repo, id_invalido):
        with pytest.raises(NoItemsFound):
            repo.get_user(id_invalido)

    def test_get_user_by_email(self, repo):
        assert repo.get_user_by_email("luquinhas24@gmail.com").id == 456

    def test_get_user_by_email_nao_encontrado(self, repo):
        with pytest.raises(NoItemsFound):
            repo.get_user_by_email("ninguem@exemplo.com")

    def test_get_user_by_email_com_texto_malicioso(self, repo):
        with pytest.raises(NoItemsFound):
            repo.get_user_by_email("x' OR '1'='1")

    def test_get_all_users(self, repo):
        assert [u.id for u in repo.get_all_users()] == [123, 456, 789]

    def test_create_user_fornecedor(self, repo):
        criado = repo.create_user(novo_fornecedor())
        assert criado.id == 790
        assert criado.nome == "João D'Ávila"
        assert criado.endereco.cep == "01001000"
        assert criado.endereco.estado == "SP"
        assert repo.get_user(790) == criado

    def test_create_user_aacd_sem_endereco(self, repo):
        criado = repo.create_user(User(nome="Ana", email="ana@aacd.org.br", senha_hash="hash", role=RoleEnum.AACD))
        assert criado.endereco is None
        assert criado.phone is None

    def test_create_user_guarda_acentos(self, repo):
        criado = repo.create_user(User(nome="Zoë Çelik", email="zoe@exemplo.com", senha_hash="h",
                                       phone="1", endereco=endereco("Brasília"), role=RoleEnum.FORNECEDOR))
        lido = repo.get_user(criado.id)
        assert lido.nome == "Zoë Çelik"
        assert lido.endereco.cidade == "Brasília"

    def test_create_user_email_repetido(self, repo):
        with pytest.raises(DuplicatedItem):
            repo.create_user(novo_fornecedor(email="luquinhas24@gmail.com"))
        assert len(repo.get_all_users()) == 3

    def test_update_user(self, repo):
        original = repo.get_user(456)
        alterado = User(id=456, nome="Lucas Silva", email=str(original.email), senha_hash=original.senha_hash,
                        phone="11888887777", endereco=endereco("Santos", "Apto 3"), role=RoleEnum.FORNECEDOR)
        resultado = repo.update_user(alterado)
        assert resultado.nome == "Lucas Silva"
        assert resultado.phone == "11888887777"
        assert resultado.endereco.cidade == "Santos"
        assert resultado.endereco.complemento == "Apto 3"
        assert repo.get_user(456) == resultado
        assert repo.get_user(123).nome == "Murilo"

    def test_update_user_remove_endereco(self, repo):
        aacd = repo.get_user(123)
        com_endereco = User(id=123, nome=aacd.nome, email=str(aacd.email), senha_hash=aacd.senha_hash,
                            endereco=endereco(), role=RoleEnum.AACD)
        assert repo.update_user(com_endereco).endereco.cidade == "São Paulo"
        sem_endereco = User(id=123, nome=aacd.nome, email=str(aacd.email), senha_hash=aacd.senha_hash,
                            endereco=None, role=RoleEnum.AACD)
        assert repo.update_user(sem_endereco).endereco is None

    def test_update_user_nao_encontrado(self, repo):
        fantasma = User(id=999, nome="X", email="x@x.com", senha_hash="h", role=RoleEnum.AACD)
        with pytest.raises(NoItemsFound):
            repo.update_user(fantasma)

    def test_update_user_email_de_outro(self, repo):
        lucas = repo.get_user(456)
        roubando = User(id=456, nome=lucas.nome, email="juliao323@gmail.com", senha_hash=lucas.senha_hash,
                        phone=lucas.phone, endereco=lucas.endereco, role=lucas.role)
        with pytest.raises(DuplicatedItem):
            repo.update_user(roubando)
        assert str(repo.get_user(456).email) == "luquinhas24@gmail.com"

    def test_delete_user(self, repo):
        criado = repo.create_user(novo_fornecedor())
        removido = repo.delete_user(criado.id)
        assert removido.id == criado.id
        with pytest.raises(NoItemsFound):
            repo.get_user(criado.id)

    def test_delete_user_nao_encontrado(self, repo):
        with pytest.raises(NoItemsFound):
            repo.delete_user(999)

    def test_delete_user_com_solicitacoes_e_proibido(self, repo):
        with pytest.raises(ForbiddenAction):
            repo.delete_user(123)
        assert repo.get_user(123).nome == "Murilo"
