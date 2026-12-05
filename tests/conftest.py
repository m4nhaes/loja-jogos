"""
Configuração dos testes de integração.

Os testes usam um MySQL real, configurado pelo .env da raiz do projeto, e esperam o banco
recém-criado com os scripts de bd/ e as senhas convertidas por rehash_senhas.py
(tests/preparar_banco.sh faz as três etapas). Cada teste que altera dados cria o próprio
jogador, de modo que a ordem de execução não importa.
"""
import os
import sys
import uuid

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
os.chdir(RAIZ)

from fastapi.testclient import TestClient  # noqa: E402

try:
    import main  # noqa: E402
    from database import conectar_banco  # noqa: E402
    conectar_banco().close()
except Exception as erro:  # banco indisponível ou .env ausente
    pytest.skip(f"MySQL de teste indisponível: {erro}", allow_module_level=True)

JOGO_PAGO = 7        # Diablo IV no conjunto de exemplo, R$ 249,90
JOGO_GRATUITO = 5    # Apex Legends, R$ 0,00


@pytest.fixture(scope="session")
def cliente():
    return TestClient(main.app)


@pytest.fixture
def novo_jogador(cliente):
    """Cadastra um jogador único e devolve (cabeçalho de autorização, dados de cadastro, id)."""
    def criar():
        sufixo = uuid.uuid4().hex[:10]
        dados = {
            "nome": f"teste_{sufixo}",
            "senha": "SenhaDeTeste1",
            "email": f"{sufixo}@teste.example",
            "telefone": sufixo[:9],
            "localizacao": "RJ",
            "cpf": sufixo,
        }
        r = cliente.post("/auth/cadastro", json=dados)
        assert r.status_code == 200, r.text
        id_jogador = r.json()["id_jogador"]
        login = cliente.post("/auth/login", json={"email": dados["email"], "senha": dados["senha"]})
        assert login.status_code == 200, login.text
        cabecalho = {"Authorization": f"Bearer {login.json()['token_acesso']}"}
        return cabecalho, dados, id_jogador
    return criar


def copias(cliente, cabecalho, jogo):
    biblioteca = cliente.get("/sincronizar/biblioteca", headers=cabecalho).json()["biblioteca"]
    return sum(1 for item in biblioteca if item["jogo_fk"] == jogo)
