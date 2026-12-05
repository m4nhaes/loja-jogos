from database import conectar_banco
from security import gerar_senha_criptografada, pwd_context

"""
Script utilitário para migração de segurança.
Identifica senhas que ainda estão armazenadas em texto puro (comum após inserção via seed)
e realiza a conversão para hash BCrypt, garantindo que o sistema de login funcione corretamente.
"""

def re_hashear_senhas():
    """
    Varre a tabela de Jogadores e atualiza senhas não criptografadas.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    # Recupera todos os jogadores para validação de senha
    cursor.execute("SELECT id, nome, senha FROM Jogador")
    jogadores = cursor.fetchall()

    atualizados = 0
    ja_hasheados = 0

    cursor_update = conexao.cursor()

    for jogador in jogadores:
        senha_atual = jogador["senha"]

        # Verifica se o conteúdo da coluna senha já é um hash reconhecido pelo passlib (BCrypt)
        if pwd_context.identify(senha_atual) is not None:
            ja_hasheados += 1
            continue

        # Se não for um hash, gera um novo a partir do texto puro
        novo_hash = gerar_senha_criptografada(senha_atual)

        cursor_update.execute(
            "UPDATE Jogador SET senha = %s WHERE id = %s",
            (novo_hash, jogador["id"])
        )
        atualizados += 1
        print(f"Senha migrada para hash -> ID: {jogador['id']} | Jogador: {jogador['nome']}")

    conexao.commit()
    cursor.close()
    cursor_update.close()
    conexao.close()

    print("\n--- Relatório de Migração ---")
    print(f"Total de registros atualizados: {atualizados}")
    print(f"Registros já protegidos (pulados): {ja_hasheados}")

if __name__ == "__main__":
    re_hashear_senhas()
