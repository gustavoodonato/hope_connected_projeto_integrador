import pytest
from src.shared.enviroments import Enviroments
from src.shared.infra.repositories.impressora_repository_mock import ImpressoraRepositoryMock
from src.shared.infra.repositories.impressora_repository_mongo import ImpressoraRepositoryMongo
from src.shared.infra.repositories.solicitacao_repository_mock import SolicitacaoRepositoryMock
from src.shared.infra.repositories.solicitacao_repository_mysql import SolicitacaoRepositoryMySQL
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock
from src.shared.infra.repositories.user_repository_mysql import UserRepositoryMySQL


class Test_Enviroments_STAGE:
    def test_stage_test_usa_mocks(self, monkeypatch):
        monkeypatch.setattr(Enviroments, "stage", "TEST")
        assert Enviroments.get_user_repo() is UserRepositoryMock
        assert Enviroments.get_impressora_repo() is ImpressoraRepositoryMock
        assert Enviroments.get_solicitacao_repo() is SolicitacaoRepositoryMock

    @pytest.mark.parametrize("stage", ["DEV", "PROD"])
    def test_stage_dev_e_prod_usam_os_bancos(self, monkeypatch, stage):
        monkeypatch.setattr(Enviroments, "stage", stage)
        assert Enviroments.get_user_repo() is UserRepositoryMySQL
        assert Enviroments.get_impressora_repo() is ImpressoraRepositoryMongo
        assert Enviroments.get_solicitacao_repo() is SolicitacaoRepositoryMySQL

    @pytest.mark.parametrize("stage", ["", "test", "OUTRO"])
    def test_stage_invalido_levanta_erro(self, monkeypatch, stage):
        monkeypatch.setattr(Enviroments, "stage", stage)
        for obter in (Enviroments.get_user_repo, Enviroments.get_impressora_repo, Enviroments.get_solicitacao_repo):
            with pytest.raises(NotImplementedError):
                obter()

    def test_criar_repositorios_reais_nao_conecta_no_banco(self, monkeypatch):
        # só consultar/gravar abre conexão; criar o objeto não pode falhar com o banco desligado
        monkeypatch.setenv("MYSQL_HOST", "host.que.nao.existe.invalid")
        monkeypatch.setenv("MONGO_URI", "mongodb://host.que.nao.existe.invalid:27017")
        UserRepositoryMySQL()
        SolicitacaoRepositoryMySQL()
        ImpressoraRepositoryMongo()
