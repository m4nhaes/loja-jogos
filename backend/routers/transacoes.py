from fastapi import APIRouter, Depends, HTTPException
from datetime import date
from database import conectar_banco
from security import validar_token
from models import CompraEntrada, AvaliacaoEntrada, AvaliacaoEdicao, DevolucaoEntrada, PresenteCompraEntrada

"""
Módulo de Transações.
Gerencia o fluxo financeiro e social da loja, incluindo compras,
sistema de presentes, avaliações e política de devoluções.
"""

router = APIRouter(prefix="/compras", tags=["Transações"])


def validar_forma_pagamento(preco: float, pagamento: str) -> None:
    """Jogo gratuito só pode ser adquirido como GRATIS, e jogo pago nunca como GRATIS."""
    if preco == 0 and pagamento != "GRATIS":
        raise HTTPException(status_code=400, detail="Jogo gratuito: use a forma de pagamento GRATIS.")
    if preco > 0 and pagamento == "GRATIS":
        raise HTTPException(status_code=400, detail="Este jogo é pago: escolha PIX, CREDITO, DEBITO ou BOLETO.")

@router.post("", summary="Registrar compra de um jogo")
def comprar(compra: CompraEntrada, dados_usuario: dict = Depends(validar_token)):
    """
    Processa a aquisição de um jogo para o próprio usuário.
    Valida o preço, registra o pagamento e vincula as cópias à biblioteca.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    # Busca informações de preço e existência do jogo
    cursor.execute("SELECT id, titulo, preco FROM Jogo WHERE id = %s", (compra.jogo_fk,))
    jogo = cursor.fetchone()

    if not jogo:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=404, detail="Jogo não encontrado.")

    try:
        validar_forma_pagamento(float(jogo["preco"]), compra.pagamento)
    except HTTPException:
        cursor.close()
        conexao.close()
        raise

    valor_total = float(jogo["preco"]) * compra.quantia
    cursor_escrita = conexao.cursor()

    try:
        # Registro histórico da transação financeira
        sql_compra = """
            INSERT INTO Compras (jogador_fk, jogo_fk, data_compra, valor_total, quantia, pagamento)
            VALUES (%s, %s, CURDATE(), %s, %s, %s)
        """
        cursor_escrita.execute(sql_compra, (
            id_jogador, compra.jogo_fk, valor_total, compra.quantia, compra.pagamento
        ))
        id_compra = cursor_escrita.lastrowid

        # Atribuição da posse do jogo na biblioteca do jogador
        sql_biblioteca = """
            INSERT INTO Biblioteca (jogador_fk, jogo_fk, data_aquisicao, compra_fk)
            VALUES (%s, %s, CURDATE(), %s)
        """
        for _ in range(compra.quantia):
            cursor_escrita.execute(sql_biblioteca, (id_jogador, compra.jogo_fk, id_compra))

        conexao.commit()
    except Exception:
        conexao.rollback()
        raise HTTPException(status_code=500, detail="Erro ao processar a transação.")
    finally:
        cursor.close()
        cursor_escrita.close()
        conexao.close()

    return {
        "mensagem": "Compra finalizada. O jogo já está disponível na sua biblioteca.",
        "id_compra": id_compra,
        "valor_pago": valor_total,
        "forma_pagamento": compra.pagamento
    }

@router.post("/presente", summary="Comprar jogo como presente")
def comprar_presente(dados: PresenteCompraEntrada, dados_usuario: dict = Depends(validar_token)):
    """
    Realiza a compra de um jogo para ser entregue a outro usuário.
    Aceita tanto o ID do amigo (int) quanto o Nome de usuário (str).
    A transação financeira fica no histórico do comprador, mas a posse vai para o presenteado.
    """
    id_comprador = dados_usuario["id_usuario"]

    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    # Busca informações do jogo
    cursor.execute("SELECT id, titulo, preco FROM Jogo WHERE id = %s", (dados.jogo_fk,))
    jogo = cursor.fetchone()

    # Busca o amigo por ID ou Nome (flexibilidade para testes e uso no App)
    if isinstance(dados.id_jogador_amigo, int):
        cursor.execute("SELECT id, nome FROM Jogador WHERE id = %s", (dados.id_jogador_amigo,))
    elif str(dados.id_jogador_amigo).isdigit():
        cursor.execute("SELECT id, nome FROM Jogador WHERE id = %s", (int(dados.id_jogador_amigo),))
    else:
        cursor.execute("SELECT id, nome FROM Jogador WHERE nome = %s", (dados.id_jogador_amigo,))

    amigo = cursor.fetchone()

    if not jogo or not amigo:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=404, detail="Jogo ou destinatário não localizado.")

    if amigo["id"] == id_comprador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=400, detail="Operação inválida para compra própria.")

    try:
        validar_forma_pagamento(float(jogo["preco"]), dados.pagamento)
    except HTTPException:
        cursor.close()
        conexao.close()
        raise

    valor_total = float(jogo["preco"]) * dados.quantia
    cursor_escrita = conexao.cursor()

    try:
        cursor_escrita.execute("""
            INSERT INTO Compras (jogador_fk, jogo_fk, data_compra, valor_total, quantia, pagamento)
            VALUES (%s, %s, CURDATE(), %s, %s, %s)
        """, (id_comprador, dados.jogo_fk, valor_total, dados.quantia, dados.pagamento))

        id_compra = cursor_escrita.lastrowid

        # Cada cópia paga vai para a biblioteca do presenteado, ligada à compra de origem
        for _ in range(dados.quantia):
            cursor_escrita.execute("""
                INSERT INTO Biblioteca (jogador_fk, jogo_fk, data_aquisicao, compra_fk)
                VALUES (%s, %s, CURDATE(), %s)
            """, (amigo["id"], dados.jogo_fk, id_compra))

        conexao.commit()
    except Exception:
        conexao.rollback()
        raise HTTPException(status_code=500, detail="Falha ao processar envio de presente.")
    finally:
        cursor.close()
        cursor_escrita.close()
        conexao.close()

    return {
        "mensagem": f"Sucesso! O presente foi enviado para {amigo['nome']}.",
        "id_compra": id_compra,
        "presenteado_para": {
            "id": amigo["id"],
            "nome": amigo["nome"]
        }
    }

# --- Submódulo de Avaliações ---

router_avaliacoes = APIRouter(prefix="/avaliacoes", tags=["Avaliações"])

@router_avaliacoes.post("", summary="Avaliar jogo")
def avaliar(avaliacao: AvaliacaoEntrada, dados_usuario: dict = Depends(validar_token)):
    """
    Registra o feedback (nota e comentário) de um usuário sobre um jogo.
    Exige que o usuário possua o jogo em sua biblioteca.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True, buffered=True)

    # Verifica se o jogador tem o jogo e se já fez alguma avaliação anterior
    cursor.execute("SELECT id FROM Biblioteca WHERE jogador_fk = %s AND jogo_fk = %s", (id_jogador, avaliacao.jogo_fk))
    if not cursor.fetchone():
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=403, detail="Acesso negado: você não possui este título.")

    cursor.execute("SELECT id FROM Avaliacao WHERE jogador_fk = %s AND jogo_fk = %s", (id_jogador, avaliacao.jogo_fk))
    if cursor.fetchone():
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=400, detail="Este jogo já foi avaliado por você.")

    cursor_escrita = conexao.cursor()
    try:
        cursor_escrita.execute("""
            INSERT INTO Avaliacao (jogador_fk, jogo_fk, comentario, nota, data_avaliacao)
            VALUES (%s, %s, %s, %s, CURDATE())
        """, (id_jogador, avaliacao.jogo_fk, avaliacao.comentario, avaliacao.nota))
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise HTTPException(status_code=500, detail="Erro ao persistir avaliação.")
    finally:
        cursor.close()
        cursor_escrita.close()
        conexao.close()

    return {"mensagem": "Obrigado pelo seu feedback!"}

@router_avaliacoes.put("/{id_avaliacao}", summary="Atualizar avaliação")
def editar_avaliacao(id_avaliacao: int, dados: AvaliacaoEdicao, dados_usuario: dict = Depends(validar_token)):
    """
    Permite alterar uma nota ou comentário já enviado anteriormente pelo autor.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("SELECT jogador_fk FROM Avaliacao WHERE id = %s", (id_avaliacao,))
    avaliacao = cursor.fetchone()

    if not avaliacao or avaliacao["jogador_fk"] != id_jogador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=403, detail="Você não tem permissão para editar esta avaliação.")

    cursor_escrita = conexao.cursor()
    cursor_escrita.execute("UPDATE Avaliacao SET nota = %s, comentario = %s WHERE id = %s",
                           (dados.nota, dados.comentario, id_avaliacao))
    conexao.commit()

    cursor.close()
    cursor_escrita.close()
    conexao.close()

    return {"mensagem": "Avaliação atualizada com sucesso."}

# --- Submódulo de Devoluções ---

router_devolucoes = APIRouter(prefix="/devolucoes", tags=["Devoluções"])

@router_devolucoes.post("/{id_compra}", summary="Solicitar reembolso")
def solicitar_devolucao(id_compra: int, dados: DevolucaoEntrada, dados_usuario: dict = Depends(validar_token)):
    """
    Gerencia a solicitação de devolução de um jogo.
    Regra: Reembolso automático se solicitado em até 7 dias após a compra.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("SELECT jogador_fk, jogo_fk, data_compra FROM Compras WHERE id = %s", (id_compra,))
    compra = cursor.fetchone()

    if not compra or compra["jogador_fk"] != id_jogador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=403, detail="Compra não localizada ou acesso negado.")

    cursor.execute("SELECT status FROM Devolucao WHERE compra_fk = %s", (id_compra,))
    devolucao_existente = cursor.fetchone()
    if devolucao_existente:
        cursor.close()
        conexao.close()
        raise HTTPException(
            status_code=400,
            detail=f"Já existe uma solicitação de devolução para esta compra ({devolucao_existente['status']})."
        )

    dias_passados = (date.today() - compra["data_compra"]).days
    aprovado = dias_passados <= 7
    status = "APROVADO" if aprovado else "RECUSADO"

    cursor_escrita = conexao.cursor()
    try:
        cursor_escrita.execute("""
            INSERT INTO Devolucao (compra_fk, motivo, data_solicitacao, status)
            VALUES (%s, %s, CURDATE(), %s)
        """, (id_compra, dados.motivo, status))

        if aprovado:
            # Remove só as cópias geradas por esta compra, estejam com o comprador ou com o presenteado
            cursor_escrita.execute("DELETE FROM Biblioteca WHERE compra_fk = %s", (id_compra,))
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise HTTPException(status_code=500, detail="Falha ao processar solicitação de devolução.")
    finally:
        cursor.close()
        cursor_escrita.close()
        conexao.close()

    return {
        "status": status,
        "mensagem": "Reembolso processado." if aprovado else "Prazo de devolução expirado (7 dias)."
    }

# --- Submódulo de Gestão de Biblioteca ---

router_biblioteca = APIRouter(prefix="/biblioteca", tags=["Biblioteca"])

@router_biblioteca.post("/{id_jogo}/presentear", summary="Transferir cópia extra")
def presentear_da_biblioteca(id_jogo: int, dados: PresenteCompraEntrada, dados_usuario: dict = Depends(validar_token)):
    """
    Permite que um usuário transfira uma cópia extra de um jogo de sua biblioteca para um amigo.
    Aceita tanto o ID do amigo (int) quanto o Nome de usuário (str).
    Requer que o doador possua pelo menos duas cópias do título.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    # Busca o amigo por ID ou Nome
    if isinstance(dados.id_jogador_amigo, int):
        cursor.execute("SELECT id, nome FROM Jogador WHERE id = %s", (dados.id_jogador_amigo,))
    elif str(dados.id_jogador_amigo).isdigit():
        cursor.execute("SELECT id, nome FROM Jogador WHERE id = %s", (int(dados.id_jogador_amigo),))
    else:
        cursor.execute("SELECT id, nome FROM Jogador WHERE nome = %s", (dados.id_jogador_amigo,))

    amigo = cursor.fetchone()

    if not amigo:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=404, detail="Jogador destinatário não encontrado.")

    if amigo["id"] == id_jogador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=400, detail="Não é possível presentear a si mesmo.")

    cursor.execute("SELECT id FROM Biblioteca WHERE jogador_fk = %s AND jogo_fk = %s", (id_jogador, id_jogo))
    copias = cursor.fetchall()

    if len(copias) <= 1:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=400, detail="Você não possui cópias extras para transferência.")

    cursor_escrita = conexao.cursor()
    try:
        # Transfere a cópia mantendo o vínculo com a compra de origem
        cursor_escrita.execute("UPDATE Biblioteca SET jogador_fk = %s, data_aquisicao = CURDATE() WHERE id = %s",
                               (amigo["id"], copias[0]["id"]))
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise HTTPException(status_code=500, detail="Erro na transferência da cópia.")
    finally:
        cursor.close()
        cursor_escrita.close()
        conexao.close()

    return {"mensagem": f"Cópia transferida com sucesso para {amigo['nome']}."}
