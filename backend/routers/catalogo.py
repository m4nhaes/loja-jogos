from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import date
from database import conectar_banco

"""
Módulo de Catálogo.
Gerencia a listagem, busca filtrada e detalhes dos jogos disponíveis na loja.
"""

router = APIRouter(prefix="/jogos", tags=["Catálogo"])

@router.get("", summary="Buscar e filtrar jogos")
def buscar_jogos(
    busca: Optional[str] = Query(None, description="Termo de busca (título ou descrição)"),
    preco_min: Optional[float] = Query(None, description="Preço mínimo"),
    preco_max: Optional[float] = Query(None, description="Preço máximo"),
    generos: Optional[list[int]] = Query(None, description="IDs dos gêneros"),
    classificacoes: Optional[list[str]] = Query(None, description="Classificações indicativas"),
    data_lancamento_min: Optional[date] = Query(None, description="Data mínima de lançamento"),
    data_lancamento_max: Optional[date] = Query(None, description="Data máxima de lançamento"),
):
    """
    Retorna uma lista de jogos baseada em diversos critérios de filtro.
    Implementa a lógica de busca dinâmica para a tela de pesquisa do aplicativo.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    # Base da consulta SQL
    sql = """
        SELECT DISTINCT j.id, j.titulo, j.preco, j.classificacao_indicativa, j.data_lancamento, j.imagem_banner, j.imagem_thumb
        FROM Jogo j
    """
    condicoes = []
    parametros = []

    # Join necessário caso haja filtro por gênero
    if generos:
        sql += " INNER JOIN Categorizacao c ON c.jogo_fk = j.id "
        placeholders = ", ".join(["%s"] * len(generos))
        condicoes.append(f"c.genero_fk IN ({placeholders})")
        parametros.extend(generos)

    # Busca textual no título ou descrição
    if busca:
        condicoes.append("(j.titulo LIKE %s OR j.descricao LIKE %s)")
        termo = f"%{busca}%"
        parametros.extend([termo, termo])

    # Filtros de faixa de preço
    if preco_min is not None:
        condicoes.append("j.preco >= %s")
        parametros.append(preco_min)

    if preco_max is not None:
        condicoes.append("j.preco <= %s")
        parametros.append(preco_max)

    # Filtro por classificações indicativas
    if classificacoes:
        placeholders = ", ".join(["%s"] * len(classificacoes))
        condicoes.append(f"j.classificacao_indicativa IN ({placeholders})")
        parametros.extend(classificacoes)

    # Filtros de data de lançamento
    if data_lancamento_min is not None:
        condicoes.append("j.data_lancamento >= %s")
        parametros.append(data_lancamento_min)

    if data_lancamento_max is not None:
        condicoes.append("j.data_lancamento <= %s")
        parametros.append(data_lancamento_max)

    # Aplicação das condições dinâmicas à cláusula WHERE
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)

    sql += " ORDER BY j.titulo"

    cursor.execute(sql, tuple(parametros))
    resultados = cursor.fetchall()

    cursor.close()
    conexao.close()

    # Formatação de campos para compatibilidade com o formato JSON
    for jogo in resultados:
        jogo["data_lancamento"] = jogo["data_lancamento"].isoformat()
        jogo["preco"] = float(jogo["preco"])

    return {
        "total": len(resultados),
        "jogos": resultados
    }

@router.get("/recomendados", summary="Jogos para destaque")
def jogos_recomendados(limite: int = Query(5, ge=1, le=50, description="Quantidade de jogos (1 a 50)")):
    """
    Seleciona jogos de forma aleatória para exibição no banner de destaques da Home.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT id, titulo, preco, classificacao_indicativa, data_lancamento, imagem_banner, imagem_thumb
        FROM Jogo
        ORDER BY RAND()
        LIMIT %s
    """, (limite,))
    
    jogos = cursor.fetchall()
    cursor.close()
    conexao.close()
    
    for jogo in jogos:
        jogo["data_lancamento"] = jogo["data_lancamento"].isoformat()
        jogo["preco"] = float(jogo["preco"])
        
    return jogos

@router.get("/mais-avaliados", summary="Jogos com melhores notas")
def jogos_mais_avaliados():
    """
    Calcula a média de notas de cada jogo e retorna o Top 10.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT j.id, j.titulo, j.preco, j.imagem_thumb, COALESCE(AVG(a.nota), 0) as media_nota
        FROM Jogo j
        LEFT JOIN Avaliacao a ON j.id = a.jogo_fk
        GROUP BY j.id
        ORDER BY media_nota DESC
        LIMIT 10
    """)
    
    jogos = cursor.fetchall()
    cursor.close()
    conexao.close()
    
    for jogo in jogos:
        jogo["preco"] = float(jogo["preco"])
        jogo["media_nota"] = float(jogo["media_nota"])
        
    return jogos

@router.get("/mais-vendidos", summary="Jogos com mais vendas")
def jogos_mais_vendidos():
    """
    Contabiliza o volume de compras de cada título e retorna os 10 mais populares.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT j.id, j.titulo, j.preco, j.imagem_thumb, COUNT(c.id) as total_vendas
        FROM Jogo j
        LEFT JOIN Compras c ON j.id = c.jogo_fk
        GROUP BY j.id
        ORDER BY total_vendas DESC
        LIMIT 10
    """)
    
    jogos = cursor.fetchall()
    cursor.close()
    conexao.close()
    
    for jogo in jogos:
        jogo["preco"] = float(jogo["preco"])
        
    return jogos

@router.get("/{id_jogo}", summary="Detalhes técnicos de um jogo")
def apresentar_jogo(id_jogo: int):
    """
    Busca todas as informações de um jogo específico para preencher a tela de detalhes.
    Inclui gêneros, estatísticas de avaliação e lista de comentários.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    # Dados básicos do jogo
    cursor.execute("""
        SELECT 
            id, titulo, descricao, preco, data_lancamento, classificacao_indicativa,
            publicadora, equipe_dev, imagem_banner, imagem_thumb
        FROM Jogo 
        WHERE id = %s
    """, (id_jogo,))
    jogo = cursor.fetchone()

    if not jogo:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=404, detail="Jogo não encontrado.")

    jogo["data_lancamento"] = jogo["data_lancamento"].isoformat()
    jogo["preco"] = float(jogo["preco"])

    # Busca os gêneros associados ao jogo
    cursor.execute("""
        SELECT g.id, g.genero
        FROM Generos g
        INNER JOIN Categorizacao c ON c.genero_fk = g.id
        WHERE c.jogo_fk = %s
    """, (id_jogo,))
    generos = cursor.fetchall()

    # Cálculo de média e contagem de avaliações
    cursor.execute("""
        SELECT AVG(nota) AS media, COUNT(*) AS total
        FROM Avaliacao
        WHERE jogo_fk = %s
    """, (id_jogo,))
    estatisticas = cursor.fetchone()
    media_notas = float(estatisticas["media"]) if estatisticas["media"] is not None else None
    total_avaliacoes = estatisticas["total"]

    # Recupera a lista de avaliações recentes feita por outros usuários
    cursor.execute("""
        SELECT a.id, j.nome AS jogador_nome, a.nota, a.comentario, a.data_avaliacao
        FROM Avaliacao a
        INNER JOIN Jogador j ON j.id = a.jogador_fk
        WHERE a.jogo_fk = %s
        ORDER BY a.data_avaliacao DESC
    """, (id_jogo,))
    avaliacoes = cursor.fetchall()
    for avaliacao in avaliacoes:
        avaliacao["data_avaliacao"] = avaliacao["data_avaliacao"].isoformat()

    cursor.close()
    conexao.close()

    return {
        **jogo,
        "generos": generos,
        "media_notas": media_notas,
        "total_avaliacoes": total_avaliacoes,
        "avaliacoes": avaliacoes
    }
