from fastapi import APIRouter, Depends, HTTPException
from database import conectar_banco
from security import validar_token

"""
Módulo de Sincronismo.
Fornece endpoints otimizados para que o aplicativo mobile possa baixar e espelhar
os dados do usuário em seu banco de dados local (SQLite), garantindo o funcionamento offline.
"""

router = APIRouter(prefix="/sincronizar", tags=["Sincronismo"])

@router.get("/biblioteca", summary="Sincronizar biblioteca do jogador")
def sincronizar_biblioteca(dados_usuario: dict = Depends(validar_token)):
    """
    Retorna a lista consolidada de jogos que o jogador possui.
    Cruza dados da posse com detalhes do catálogo (título, preço, classificação)
    para facilitar a persistência local no dispositivo.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            b.id AS id_biblioteca,
            b.jogo_fk,
            j.titulo,
            j.preco,
            j.classificacao_indicativa,
            b.data_aquisicao
        FROM Biblioteca b
        INNER JOIN Jogo j ON j.id = b.jogo_fk
        WHERE b.jogador_fk = %s
        ORDER BY b.data_aquisicao DESC
    """, (id_jogador,))

    itens = cursor.fetchall()
    cursor.close()
    conexao.close()

    # Conversão de tipos para serialização JSON
    for item in itens:
        item["preco"] = float(item["preco"])
        item["data_aquisicao"] = item["data_aquisicao"].isoformat()

    return {
        "total": len(itens),
        "biblioteca": itens
    }

@router.get("/historico-compras", summary="Sincronizar histórico de compras")
def sincronizar_historico_compras(dados_usuario: dict = Depends(validar_token)):
    """
    Exporta o histórico financeiro do jogador, incluindo status de reembolsos/devoluções.
    Permite que o usuário visualize seu histórico mesmo sem conexão à internet.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            c.id AS id_compra,
            c.jogo_fk,
            j.titulo,
            c.data_compra,
            c.valor_total,
            c.quantia,
            c.pagamento,
            d.status AS status_devolucao,
            d.data_solicitacao AS data_solicitacao_devolucao
        FROM Compras c
        INNER JOIN Jogo j ON j.id = c.jogo_fk
        LEFT JOIN Devolucao d ON d.compra_fk = c.id
        WHERE c.jogador_fk = %s
        ORDER BY c.data_compra DESC
    """, (id_jogador,))

    compras = cursor.fetchall()
    cursor.close()
    conexao.close()

    for compra in compras:
        compra["data_compra"] = compra["data_compra"].isoformat()
        compra["valor_total"] = float(compra["valor_total"])
        if compra["data_solicitacao_devolucao"]:
            compra["data_solicitacao_devolucao"] = compra["data_solicitacao_devolucao"].isoformat()

    return {
        "total": len(compras),
        "compras": compras
    }

@router.get("/minhas-avaliacoes", summary="Sincronizar avaliações do jogador")
def sincronizar_avaliacoes(dados_usuario: dict = Depends(validar_token)):
    """
    Recupera todos os feedbacks enviados pelo usuário para sincronização com o banco local.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            a.id AS id_avaliacao,
            a.jogo_fk,
            j.titulo,
            a.nota,
            a.comentario,
            a.data_avaliacao
        FROM Avaliacao a
        INNER JOIN Jogo j ON j.id = a.jogo_fk
        WHERE a.jogador_fk = %s
        ORDER BY a.data_avaliacao DESC
    """, (id_jogador,))

    avaliacoes = cursor.fetchall()
    cursor.close()
    conexao.close()

    for avaliacao in avaliacoes:
        avaliacao["data_avaliacao"] = avaliacao["data_avaliacao"].isoformat()

    return {
        "total": len(avaliacoes),
        "avaliacoes": avaliacoes
    }

@router.get("/meus-dados", summary="Sincronizar dados do perfil")
def sincronizar_meus_dados(dados_usuario: dict = Depends(validar_token)):
    """
    Retorna o estado atualizado do perfil do jogador, incluindo cálculos de XP e Nível.
    Regras de Gamificação:
    - 10 XP por jogo na biblioteca.
    - 5 XP por avaliação realizada.
    - Evolução de nível a cada 50 XP.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("SELECT id, nome, email, telefone, localizacao, cpf FROM Jogador WHERE id = %s", (id_jogador,))
    jogador = cursor.fetchone()

    if not jogador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=404, detail="Jogador não localizado.")

    # Contabilidade para o sistema de progressão (XP/Nível)
    cursor.execute("SELECT COUNT(id) AS total FROM Biblioteca WHERE jogador_fk = %s", (id_jogador,))
    total_jogos = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(id) AS total FROM Avaliacao WHERE jogador_fk = %s", (id_jogador,))
    total_avaliacoes = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(id) AS total FROM Compras WHERE jogador_fk = %s", (id_jogador,))
    total_compras = cursor.fetchone()["total"]

    xp_total = (total_jogos * 10) + (total_avaliacoes * 5)
    nivel = (xp_total // 50) + 1

    jogador.update({
        "xp": xp_total,
        "nivel": nivel,
        "total_jogos": total_jogos,
        "total_avaliacoes": total_avaliacoes,
        "total_compras": total_compras
    })

    # Busca apelidos associados à conta
    cursor.execute("SELECT id, apelido FROM Apelidos WHERE jogador_fk = %s", (id_jogador,))
    jogador["apelidos"] = cursor.fetchall()

    cursor.close()
    conexao.close()

    return jogador
