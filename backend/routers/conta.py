from fastapi import APIRouter, Depends, HTTPException
from mysql.connector import IntegrityError
from database import conectar_banco
from security import validar_token, verificar_senha, gerar_senha_criptografada
from models import ContaEdicao, ApelidoEntrada, ApelidoEdicao

"""
Módulo de Gerenciamento de Conta e Perfil.
Permite que os usuários atualizem seus dados pessoais, gerenciem apelidos e realizem a exclusão da conta.
"""

router = APIRouter(prefix="/usuarios", tags=["Conta"])

@router.put("/meus-dados", summary="Atualizar dados da conta")
def editar_conta(dados: ContaEdicao, dados_usuario: dict = Depends(validar_token)):
    """
    Atualiza as informações do perfil do usuário logado.
    Implementa atualização parcial: apenas os campos enviados no corpo da requisição são alterados.
    A alteração de senha exige a validação da senha atual.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    try:
        cursor = conexao.cursor(dictionary=True)

        # Recupera a senha atual para validação em caso de troca de senha
        cursor.execute("SELECT senha FROM Jogador WHERE id = %s", (id_jogador,))
        jogador_atual = cursor.fetchone()

        if not jogador_atual:
            raise HTTPException(status_code=404, detail="Usuário não encontrado.")

        campos_para_atualizar = []
        valores = []

        # Verificação dinâmica dos campos fornecidos
        if dados.nome and dados.nome.strip():
            campos_para_atualizar.append("nome = %s")
            valores.append(dados.nome.strip())

        if dados.telefone and dados.telefone.strip():
            campos_para_atualizar.append("telefone = %s")
            valores.append(dados.telefone.strip())

        if dados.localizacao and dados.localizacao.strip():
            campos_para_atualizar.append("localizacao = %s")
            valores.append(dados.localizacao.strip())

        # Lógica de segurança para troca de senha
        if dados.senha_nova and dados.senha_nova.strip():
            if not dados.senha_atual:
                raise HTTPException(status_code=400, detail="A senha atual é obrigatória para definir uma nova senha.")

            if not verificar_senha(dados.senha_atual, jogador_atual["senha"]):
                raise HTTPException(status_code=401, detail="A senha atual informada está incorreta.")

            campos_para_atualizar.append("senha = %s")
            valores.append(gerar_senha_criptografada(dados.senha_nova))

        if not campos_para_atualizar:
            raise HTTPException(status_code=400, detail="Nenhuma informação válida para atualização foi fornecida.")

        valores.append(id_jogador)
        sql = f"UPDATE Jogador SET {', '.join(campos_para_atualizar)} WHERE id = %s"

        cursor_escrita = conexao.cursor()
        try:
            cursor_escrita.execute(sql, tuple(valores))
        except IntegrityError:
            raise HTTPException(status_code=400, detail="Nome ou telefone já utilizado por outro jogador.")
        conexao.commit()
    finally:
        conexao.close()

    return {"mensagem": "Perfil atualizado com sucesso."}

@router.delete("/minha-conta", summary="Apagar a conta do jogador")
def apagar_conta(dados_usuario: dict = Depends(validar_token)):
    """
    Remove permanentemente todos os dados vinculados ao usuário.
    Realiza a limpeza em cascata manual para garantir a integridade referencial do banco de dados.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor()

    try:
        # Remoção em ordem para respeitar chaves estrangeiras
        cursor.execute("DELETE FROM Avaliacao WHERE jogador_fk = %s", (id_jogador,))
        cursor.execute("DELETE FROM Devolucao WHERE compra_fk IN (SELECT id FROM Compras WHERE jogador_fk = %s)", (id_jogador,))
        cursor.execute("DELETE FROM Compras WHERE jogador_fk = %s", (id_jogador,))
        cursor.execute("DELETE FROM Biblioteca WHERE jogador_fk = %s", (id_jogador,))
        cursor.execute("DELETE FROM Apelidos WHERE jogador_fk = %s", (id_jogador,))
        cursor.execute("DELETE FROM Jogador WHERE id = %s", (id_jogador,))
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise HTTPException(status_code=500, detail="Erro interno ao processar a exclusão da conta.")
    finally:
        cursor.close()
        conexao.close()

    return {"mensagem": "Sua conta e todos os dados associados foram removidos."}

# --- Submódulo de Apelidos ---

router_apelidos = APIRouter(prefix="/apelidos", tags=["Apelidos"])

@router_apelidos.post("", summary="Criar um novo apelido")
def criar_apelido(dados: ApelidoEntrada, dados_usuario: dict = Depends(validar_token)):
    """
    Vincula um novo apelido único à conta do jogador.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute("INSERT INTO Apelidos (jogador_fk, apelido) VALUES (%s, %s)", (id_jogador, dados.apelido))
        conexao.commit()
        novo_id = cursor.lastrowid
    except Exception:
        raise HTTPException(status_code=400, detail="Este apelido já está sendo utilizado por outro jogador.")
    finally:
        cursor.close()
        conexao.close()

    return {"mensagem": "Apelido registrado.", "id": novo_id}

@router_apelidos.put("/{id_apelido}", summary="Editar um apelido")
def editar_apelido(id_apelido: int, dados: ApelidoEdicao, dados_usuario: dict = Depends(validar_token)):
    """
    Altera um apelido existente, verificando se o solicitante é o proprietário.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("SELECT jogador_fk FROM Apelidos WHERE id = %s", (id_apelido,))
    apelido = cursor.fetchone()

    if not apelido or apelido["jogador_fk"] != id_jogador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=403, detail="Permissão negada para editar este apelido.")

    cursor_escrita = conexao.cursor()
    try:
        cursor_escrita.execute("UPDATE Apelidos SET apelido = %s WHERE id = %s", (dados.apelido, id_apelido))
        conexao.commit()
    except Exception:
        raise HTTPException(status_code=400, detail="Falha ao atualizar: apelido já em uso.")
    finally:
        cursor.close()
        cursor_escrita.close()
        conexao.close()

    return {"mensagem": "Apelido atualizado."}

@router_apelidos.delete("/{id_apelido}", summary="Remover um apelido")
def apagar_apelido(id_apelido: int, dados_usuario: dict = Depends(validar_token)):
    """
    Remove um apelido associado à conta.
    """
    id_jogador = dados_usuario["id_usuario"]
    conexao = conectar_banco()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("SELECT jogador_fk FROM Apelidos WHERE id = %s", (id_apelido,))
    apelido = cursor.fetchone()

    if not apelido or apelido["jogador_fk"] != id_jogador:
        cursor.close()
        conexao.close()
        raise HTTPException(status_code=403, detail="Permissão negada para remover este apelido.")

    cursor_escrita = conexao.cursor()
    cursor_escrita.execute("DELETE FROM Apelidos WHERE id = %s", (id_apelido,))
    conexao.commit()

    cursor.close()
    cursor_escrita.close()
    conexao.close()

    return {"mensagem": "Apelido removido com sucesso."}
