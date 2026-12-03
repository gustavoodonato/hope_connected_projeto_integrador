from datetime import datetime

import pytest
from src.shared.domain.entities.arquivo3d import Arquivo3D
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_solicitacao_enum import StatusSolicitacaoEnum
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction, NoItemsFound
from src.shared.infra.repositories.solicitacao_repository_mysql import SolicitacaoRepositoryMySQL


def nova(id_solicitante=123, descricao="Ajuste fino, tamanho 38") -> Solicitacao:
    return Solicitacao(
        id_usuario_solicitante=id_solicitante,
        nome_peca="Órtese de tornozelo",
        material_requerido="TPU",
        quantidade=3,
        prioridade=PrioridadeSolicitacaoEnum.ALTA,
        descricao=descricao,
        arquivo_3d=Arquivo3D(nome_original="ortese.stl", chave_armazenamento="solicitacoes/123/zzzz.stl",
                             extensao="stl", tamanho_bytes=999),
    )


@pytest.fixture
def repo(banco_mysql):
    return SolicitacaoRepositoryMySQL()


class Test_SolicitacaoRepositoryMySQL:
    def test_implementa_a_interface(self, repo):
        assert isinstance(repo, ISolicitacaoRepository)

    def test_get_solicitacao_aberta(self, repo):
        s = repo.get_solicitacao(1)
        assert s.id == 1
        assert s.id_usuario_solicitante == 123
        assert s.id_usuario_destinatario is None
        assert s.nome_peca == "Prótese de mão"
        assert s.material_requerido == "PLA"
        assert s.quantidade == 2
        assert s.prioridade == PrioridadeSolicitacaoEnum.ALTA
        assert s.status == StatusSolicitacaoEnum.ABERTO
        assert s.descricao is None
        assert s.data_criacao == datetime(2026, 11, 10, 9, 0, 0)
        assert s.arquivo_3d.nome_original == "protese_mao.stl"
        assert s.arquivo_3d.chave_armazenamento == "solicitacoes/123/aaaa0001.stl"
        assert s.arquivo_3d.extensao == ".stl"
        assert s.arquivo_3d.tamanho_bytes == 2048

    def test_get_solicitacao_em_producao_tem_destinatario(self, repo):
        s = repo.get_solicitacao(2)
        assert s.id_usuario_destinatario == 456
        assert s.status == StatusSolicitacaoEnum.EM_PRODUCAO
        assert s.prioridade == PrioridadeSolicitacaoEnum.MEDIA

    def test_get_solicitacao_aceita_id_como_texto(self, repo):
        assert repo.get_solicitacao("3").nome_peca == "Suporte de dedo"

    @pytest.mark.parametrize("id_invalido", [999, "abc", None])
    def test_get_solicitacao_nao_encontrada(self, repo, id_invalido):
        with pytest.raises(NoItemsFound):
            repo.get_solicitacao(id_invalido)

    def test_listas(self, repo):
        assert [s.id for s in repo.get_solicitacoes_by_solicitante(123)] == [1, 2, 3, 4]
        assert [s.id for s in repo.get_solicitacoes_by_destinatario(456)] == [2]
        assert [s.id for s in repo.get_solicitacoes_by_destinatario("789")] == [4]
        assert [s.id for s in repo.get_solicitacoes_abertas()] == [1, 3]

    @pytest.mark.parametrize("id_inexistente", [999, "abc", None])
    def test_listas_sem_resultado(self, repo, id_inexistente):
        assert repo.get_solicitacoes_by_solicitante(id_inexistente) == []
        assert repo.get_solicitacoes_by_destinatario(id_inexistente) == []

    def test_create_solicitacao(self, repo):
        criada = repo.create_solicitacao(nova())
        assert criada.id == 5
        assert criada.status == StatusSolicitacaoEnum.ABERTO
        assert criada.id_usuario_destinatario is None
        assert criada.descricao == "Ajuste fino, tamanho 38"
        assert criada.arquivo_3d.extensao == ".stl"
        assert criada.arquivo_3d.tamanho_bytes == 999
        assert repo.get_solicitacao(5) == criada

    def test_create_solicitacao_aparece_nas_listas(self, repo):
        repo.create_solicitacao(nova())
        assert [s.id for s in repo.get_solicitacoes_abertas()] == [1, 3, 5]
        assert [s.id for s in repo.get_solicitacoes_by_solicitante(123)] == [1, 2, 3, 4, 5]

    def test_create_solicitacao_solicitante_inexistente(self, repo):
        with pytest.raises(NoItemsFound):
            repo.create_solicitacao(nova(id_solicitante=999))

    def test_update_status_e_destinatario(self, repo):
        s = repo.update_solicitacao(1, status=StatusSolicitacaoEnum.EM_PRODUCAO, id_usuario_destinatario=789)
        assert s.status == StatusSolicitacaoEnum.EM_PRODUCAO
        assert s.id_usuario_destinatario == 789
        assert [x.id for x in repo.get_solicitacoes_abertas()] == [3]
        assert [x.id for x in repo.get_solicitacoes_by_destinatario(789)] == [1, 4]

    def test_update_mantem_o_que_nao_foi_informado(self, repo):
        s = repo.update_solicitacao(1, quantidade=10, descricao="Com acentuação: ção")
        assert s.quantidade == 10
        assert s.descricao == "Com acentuação: ção"
        assert s.nome_peca == "Prótese de mão"
        assert s.id_usuario_solicitante == 123
        assert s.prioridade == PrioridadeSolicitacaoEnum.ALTA
        assert s.data_criacao == datetime(2026, 11, 10, 9, 0, 0)
        assert s.arquivo_3d.chave_armazenamento == "solicitacoes/123/aaaa0001.stl"

    def test_update_todos_os_campos(self, repo):
        s = repo.update_solicitacao(
            3, nome_peca="Suporte de polegar", material_requerido="ABS", quantidade=7,
            prioridade=PrioridadeSolicitacaoEnum.BAIXA, descricao="x", status=StatusSolicitacaoEnum.CANCELADO,
            id_usuario_destinatario=456)
        assert repo.get_solicitacao(3) == s
        assert s.nome_peca == "Suporte de polegar"
        assert s.material_requerido == "ABS"
        assert s.status == StatusSolicitacaoEnum.CANCELADO

    def test_update_nao_encontrada(self, repo):
        with pytest.raises(NoItemsFound):
            repo.update_solicitacao(999, nome_peca="Qualquer")

    @pytest.mark.parametrize("campo, valor", [("nome_peca", "   "), ("quantidade", 0)])
    def test_update_valor_invalido_mantem_o_original(self, repo, campo, valor):
        with pytest.raises(EntityError):
            repo.update_solicitacao(1, **{campo: valor})
        original = repo.get_solicitacao(1)
        assert original.nome_peca == "Prótese de mão"
        assert original.quantidade == 2

    def test_update_destinatario_inexistente(self, repo):
        with pytest.raises(NoItemsFound):
            repo.update_solicitacao(1, id_usuario_destinatario=999)
        assert repo.get_solicitacao(1).id_usuario_destinatario is None

    def test_delete_solicitacao(self, repo):
        removida = repo.delete_solicitacao(1)
        assert removida.id == 1
        with pytest.raises(NoItemsFound):
            repo.get_solicitacao(1)
        assert [s.id for s in repo.get_solicitacoes_abertas()] == [3]

    def test_delete_solicitacao_com_atendimento_e_proibido(self, repo):
        with pytest.raises(ForbiddenAction):
            repo.delete_solicitacao(2)
        assert repo.get_solicitacao(2).nome_peca == "Órtese de punho"

    def test_delete_solicitacao_nao_encontrada(self, repo):
        with pytest.raises(NoItemsFound):
            repo.delete_solicitacao(999)
