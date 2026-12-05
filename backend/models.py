import unicodedata
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Union, Literal

"""
Modelos de dados (Pydantic) para validação e serialização das requisições e respostas da API.
Estes modelos garantem a integridade dos dados trafegados entre o aplicativo mobile e o backend.
"""

# --- Autenticação e Usuários ---

class JogadorCadastro(BaseModel):
    """Modelo para registro de novo usuário."""
    nome: str
    senha: str
    email: str
    telefone: str
    localizacao: str
    cpf: str

class JogadorLogin(BaseModel):
    """Modelo para credenciais de acesso."""
    email: str
    senha: str

class RespostaLogin(BaseModel):
    """Dados retornados após uma autenticação bem-sucedida."""
    token_acesso: str
    tipo_token: str
    usuario: dict

# --- Catálogo de Jogos ---

class GeneroResposta(BaseModel):
    """Representação de um gênero de jogo."""
    id: int
    genero: str

class JogoResumo(BaseModel):
    """Visão simplificada de um jogo para listagens e carrosséis."""
    id: int
    titulo: str
    preco: float
    classificacao_indicativa: str
    data_lancamento: str
    imagem_banner: Optional[str] = None
    imagem_thumb: Optional[str] = None

class AvaliacaoResposta(BaseModel):
    """Dados de uma avaliação feita por um jogador para exibição pública."""
    id: int
    jogador_nome: str
    nota: float
    comentario: Optional[str]
    data_avaliacao: str

class JogoDetalhe(BaseModel):
    """Informações completas de um jogo, incluindo lista de gêneros e avaliações."""
    id: int
    titulo: str
    equipe_dev: str
    publicadora: str
    data_lancamento: str
    descricao: Optional[str]
    preco: float
    classificacao_indicativa: str
    generos: List[GeneroResposta]
    media_notas: Optional[float]
    total_avaliacoes: int
    avaliacoes: List[AvaliacaoResposta]

# --- Transações e Compras ---

FormaPagamento = Literal["GRATIS", "PIX", "CREDITO", "DEBITO", "BOLETO"]
QUANTIA_MAXIMA = 10

def normalizar_pagamento(valor):
    """Aceita maiúsculas/minúsculas e acentos (o app envia 'CRÉDITO' e 'GRÁTIS')."""
    if isinstance(valor, str):
        sem_acento = unicodedata.normalize("NFKD", valor).encode("ascii", "ignore").decode()
        return sem_acento.strip().upper()
    return valor

class CompraEntrada(BaseModel):
    """Dados para registrar a compra de um jogo."""
    jogo_fk: int
    pagamento: FormaPagamento = "PIX"
    quantia: int = Field(1, ge=1, le=QUANTIA_MAXIMA)

    _normalizar = field_validator("pagamento", mode="before")(normalizar_pagamento)

class PresenteCompraEntrada(BaseModel):
    """Dados para compra de jogo como presente para outro usuário."""
    jogo_fk: int
    # id_jogador_amigo agora aceita tanto o ID (int) quanto o Nome do usuário (str)
    id_jogador_amigo: Union[int, str]
    pagamento: FormaPagamento = "GRATIS"
    quantia: int = Field(1, ge=1, le=QUANTIA_MAXIMA)

    _normalizar = field_validator("pagamento", mode="before")(normalizar_pagamento)

class DevolucaoEntrada(BaseModel):
    """Dados para solicitação de reembolso/devolução."""
    motivo: str = Field(max_length=255)

# --- Feedback e Avaliações ---

class AvaliacaoEntrada(BaseModel):
    """Dados para submissão de uma nova avaliação (nota inteira de 0 a 5, como na coluna do banco)."""
    jogo_fk: int
    nota: int = Field(ge=0, le=5)
    comentario: Optional[str] = Field(None, max_length=500)

class AvaliacaoEdicao(BaseModel):
    """Dados para atualização de uma avaliação existente."""
    nota: int = Field(ge=0, le=5)
    comentario: Optional[str] = Field(None, max_length=500)
# --- Perfil e Configurações da Conta ---

class ContaEdicao(BaseModel):
    """Dados para atualização do perfil do usuário. Campos opcionais para atualizações parciais."""
    nome: Optional[str] = None
    telefone: Optional[str] = None
    localizacao: Optional[str] = None
    senha_atual: Optional[str] = None
    senha_nova: Optional[str] = None

class ApelidoEntrada(BaseModel):
    """Criação de um novo apelido associado à conta."""
    apelido: str

class ApelidoEdicao(BaseModel):
    """Edição de um apelido existente."""
    apelido: str
