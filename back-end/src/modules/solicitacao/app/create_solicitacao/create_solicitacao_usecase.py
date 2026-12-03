from pathlib import Path
from typing import Optional
from pydantic import ValidationError
from src.shared.domain.entities.arquivo3d import Arquivo3D
from src.shared.domain.entities.solicitacao import Solicitacao
from src.shared.domain.enums.prioridade_solicitacao_enum import PrioridadeSolicitacaoEnum
from src.shared.domain.enums.status_disponibilidade_enum import StatusDisponibilidadeEnum
from src.shared.domain.enums.role_enum import RoleEnum
from src.shared.domain.repositories.arquivo_storage_interface import IArquivoStorage, gerar_chave_armazenamento
from src.shared.domain.repositories.solicitacao_repository_interface import ISolicitacaoRepository
from src.shared.domain.repositories.user_repository_interface import IUserRepository
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import ForbiddenAction
from src.shared.helpers.solicitcao_acess import buscar_requester


class CreateSolicitacaoUsecase:
    def __init__(self, user_repo, solicitacao_repo, impressora_repo, arquivo_storage):
        self.user_repo = user_repo
        self.solicitacao_repo = solicitacao_repo
        self.impressora_repo = impressora_repo
        self.arquivo_storage = arquivo_storage

    def __call__(self, requester_id: int, nome_peca: str,
                 nome_arquivo: str, conteudo_arquivo: bytes,
                 material_requerido: Optional[str] = None, quantidade: int = 1,
                 prioridade: PrioridadeSolicitacaoEnum = PrioridadeSolicitacaoEnum.MEDIA,
                 descricao: Optional[str] = None,
                 id_impressora: Optional[int] = None) -> Solicitacao:
        requester = buscar_requester(self.user_repo, requester_id)

        if requester.role != RoleEnum.AACD:
            raise ForbiddenAction("criar solicitação")

        nome_original = Path(nome_arquivo.replace("\\", "/")).name
        extensao = Path(nome_original).suffix

        try:
            arquivo = Arquivo3D(
                nome_original=nome_original,
                chave_armazenamento=gerar_chave_armazenamento(requester.id, extensao),
                extensao=extensao,
                tamanho_bytes=len(conteudo_arquivo),
            )
        except ValidationError as err:
            loc = err.errors()[0]["loc"]
            raise EntityError(str(loc[0]) if loc else "arquivo_3d") from err

        solicitacao = Solicitacao(
            id_usuario_solicitante=requester.id,
            nome_peca=nome_peca,
            material_requerido=material_requerido,
            quantidade=quantidade,
            prioridade=prioridade,
            descricao=descricao,
            arquivo_3d=arquivo,
        )

        self.arquivo_storage.salvar(arquivo.chave_armazenamento, conteudo_arquivo)
        try:
            criada = self.solicitacao_repo.create_solicitacao(solicitacao)
        except Exception:
            self.arquivo_storage.deletar(arquivo.chave_armazenamento)
            raise

        # novo: marca a impressora como em uso depois que a solicitação foi gravada
        if id_impressora is not None:
            self.impressora_repo.update_impressora(
                id_impressora,
                status_disponibilidade=StatusDisponibilidadeEnum.EM_USO,
            )

        return criada