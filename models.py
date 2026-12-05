from pydantic import BaseModel
from typing import Optional, List, Union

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

class CompraEntrada(BaseModel):
    """Dados para registrar a compra de um jogo."""
    jogo_fk: int
    pagamento: str = "PIX"  # Opções: 'GRATIS','PIX','CREDITO','DEBITO','BOLETO'
    quantia: int = 1

class PresenteCompraEntrada(BaseModel):
    """Dados para compra de jogo como presente para outro usuário."""
    jogo_fk: int
    # id_jogador_amigo agora aceita tanto o ID (int) quanto o Nome do usuário (str)
    id_jogador_amigo: Union[int, str]
    pagamento: str = "GRATIS"
    quantia: int = 1

class DevolucaoEntrada(BaseModel):
    """Dados para solicitação de reembolso/devolução."""
    motivo: str

# --- Feedback e Avaliações ---

class AvaliacaoEntrada(BaseModel):
    """Dados para submissão de uma nova avaliação."""
    jogo_fk: int
    nota: float
    comentario: Optional[str] = None

class AvaliacaoEdicao(BaseModel):
    """Dados para atualização de uma avaliação existente."""
    nota: float
    comentario: Optional[str] = None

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
