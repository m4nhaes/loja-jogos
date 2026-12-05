import mysql.connector
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente definidas no arquivo .env
load_dotenv()

def conectar_banco():
    """
    Estabelece e retorna uma conexão ativa com o banco de dados MySQL.

    Utiliza as credenciais (host, usuário, senha e nome do banco) configuradas
    nas variáveis de ambiente para garantir a segurança e flexibilidade do ambiente.
    """
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
