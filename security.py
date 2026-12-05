import os
import jwt
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

"""
Módulo de Segurança e Criptografia.
Centraliza a lógica de hashing de senhas e gerenciamento de tokens JWT.
"""

load_dotenv()

# Chave secreta carregada das variáveis de ambiente para assinatura do token
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

if not SECRET_KEY or len(SECRET_KEY) < 32:
    # Sem chave, o PyJWT assinaria tokens com uma chave vazia ou falharia só no primeiro login.
    raise RuntimeError("Defina SECRET_KEY no .env com pelo menos 32 caracteres (veja .env.example).")

# Configuração do contexto de criptografia utilizando o algoritmo BCrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = HTTPBearer()

def gerar_senha_criptografada(senha: str) -> str:
    """
    Transforma uma senha em texto puro em um hash seguro.
    """
    return pwd_context.hash(senha)

def verificar_senha(senha_pura: str, senha_criptografada: str) -> bool:
    """
    Compara uma senha fornecida com o hash armazenado no banco de dados.
    """
    return pwd_context.verify(senha_pura, senha_criptografada)

def criar_token_acesso(dados: dict) -> str:
    """
    Gera um token JWT para autenticação.
    Configurado com validade de 30 dias para facilitar a experiência do usuário no mobile.
    """
    payload = dados.copy()
    expiracao = datetime.now(timezone.utc) + timedelta(days=30)
    payload.update({"exp": expiracao})
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def validar_token(credenciais: HTTPAuthorizationCredentials = Depends(oauth2_scheme)) -> dict:
    """
    Middleware/Dependência para rotas protegidas.
    Decodifica e valida o token JWT enviado no header 'Authorization'.
    Retorna os dados do usuário contidos no payload ou levanta uma exceção 401.
    """
    token = credenciais.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        usuario_id: int = payload.get("id_usuario")
        nome_usuario: str = payload.get("nome_usuario")

        if usuario_id is None:
            raise HTTPException(
                status_code=401,
                detail="Token inválido: identificador do usuário ausente."
            )

        return {"id_usuario": usuario_id, "nome_usuario": nome_usuario}

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="A sessão expirou. Por favor, realize o login novamente."
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=401,
            detail="Token de acesso inválido ou corrompido."
        )
