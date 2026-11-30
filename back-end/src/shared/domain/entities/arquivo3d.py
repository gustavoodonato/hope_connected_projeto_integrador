from pydantic import BaseModel, ConfigDict, Field, field_validator

EXTENSOES_PERMITIDAS = {"stl", "3mf", "obj", "step", "stp"}
TAMANHO_MAXIMO_BYTES = 50 * 1024 * 1024

class Arquivo3D(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    nome_original: str = Field(
        ...,
        max_length=255,
        description="Nome original do arquivo enviado"
    )

    chave_armazenamento: str = Field(
        ...,
        max_length=500,
        description="Caminho relativo do arquivo dentro do armazenamento (ex: solicitacoes/123/abc.stl)"
    )

    extensao: str = Field(
        ...,
        description="Extensão do arquivo 3D, com ponto e minúscula (ex: .stl)"
    )

    tamanho_bytes: int = Field(
        ...,
        gt=0,
        le=TAMANHO_MAXIMO_BYTES,
        description="Tamanho do arquivo em bytes"
    )

    @field_validator('nome_original')
    @classmethod
    def validar_nome_original(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("nome do arquivo não pode ser vazio")
        return v

    @field_validator('extensao')
    @classmethod
    def validar_extensao(cls, v: str) -> str:
        sem_ponto = v.strip().lstrip('.').lower()
        if sem_ponto not in EXTENSOES_PERMITIDAS:
            raise ValueError(f"extensão inválida, permitidas: {sorted(EXTENSOES_PERMITIDAS)}")
        return f".{sem_ponto}"

    @field_validator('chave_armazenamento')
    @classmethod
    def validar_chave(cls, v: str) -> str:
        v = v.strip()
        if not v or v.startswith(('/', '\\')) or '..' in v:
            raise ValueError("chave de armazenamento inválida")
        return v
