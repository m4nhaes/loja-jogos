from fastapi import APIRouter, HTTPException
from mysql.connector import IntegrityError
from database import conectar_banco
from security import gerar_senha_criptografada, verificar_senha, criar_token_acesso
from models import JogadorCadastro, JogadorLogin

"""
Módulo de Autenticação.
Responsável pelo registro de novos usuários e geração de tokens de acesso (JWT).
"""

router = APIRouter(prefix="/auth", tags=["Autenticação"])

@router.post("/cadastro", summary="Registrar novo jogador")
def cadastrar(jogador: JogadorCadastro):
    """
    Cria uma nova conta de jogador.
    A senha é criptografada antes do armazenamento para garantir a segurança.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    senha_segura = gerar_senha_criptografada(jogador.senha)

    try:
        sql = """
            INSERT INTO Jogador (nome, senha, email, telefone, localizacao, cpf)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            jogador.nome,
            senha_segura,
            jogador.email,
            jogador.telefone,
            jogador.localizacao,
            jogador.cpf
        ))
        conexao.commit()
        novo_id = cursor.lastrowid
    except IntegrityError:
        # Violação de unicidade: nome, e-mail, telefone ou CPF já existentes
        raise HTTPException(
            status_code=400,
            detail="Nome, e-mail, telefone ou CPF já cadastrado no sistema."
        )
    finally:
        cursor.close()
        conexao.close()

    return {
        "mensagem": "Cadastro realizado com sucesso!",
        "id_jogador": novo_id
    }

@router.post("/login", summary="Autenticar jogador e obter token")
def login(credenciais: JogadorLogin):
    """
    Realiza a autenticação do usuário.
    Retorna o token JWT e os dados de perfil para sincronização inicial no dispositivo móvel.
    """
    conexao = conectar_banco()
    # buffered=True evita problemas com resultados pendentes no cursor
    cursor = conexao.cursor(dictionary=True, buffered=True)

    # Busca o usuário por e-mail ou nome de usuário
    cursor.execute(
        "SELECT id, nome, email, telefone, localizacao, cpf, senha FROM Jogador WHERE email = %s OR nome = %s",
        (credenciais.email, credenciais.email)
    )
    jogador = cursor.fetchone()

    cursor.close()
    conexao.close()

    # Validação de existência e verificação da senha criptografada
    if not jogador or not verificar_senha(credenciais.senha, jogador["senha"]):
        raise HTTPException(
            status_code=401,
            detail="Credenciais inválidas. Verifique seu e-mail e senha."
        )

    # Geração do token de acesso JWT
    token = criar_token_acesso({
        "id_usuario": jogador["id"],
        "nome_usuario": jogador["nome"]
    })

    return {
        "token_acesso": token,
        "tipo_token": "bearer",
        "usuario": {
            "id": jogador["id"],
            "nome": jogador["nome"],
            "email": jogador["email"],
            "telefone": jogador["telefone"],
            "localizacao": jogador["localizacao"],
            "cpf": jogador["cpf"]
        }
    }
