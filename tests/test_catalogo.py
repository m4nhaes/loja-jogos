def test_lista_todos_os_jogos(cliente):
    r = cliente.get("/jogos")
    assert r.status_code == 200
    assert r.json()["total"] == 25


def test_filtros_combinados_reduzem_a_lista(cliente):
    todos = cliente.get("/jogos").json()["total"]
    filtrados = cliente.get("/jogos", params={"preco_max": 0}).json()
    assert 0 < filtrados["total"] < todos
    assert all(jogo["preco"] == 0 for jogo in filtrados["jogos"])


def test_detalhe_de_jogo_traz_generos_e_avaliacoes(cliente):
    r = cliente.get("/jogos/1")
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["generos"] and "avaliacoes" in corpo
    assert corpo["descricao"] == "Aventura de ação em terceira pessoa galáctica"


def test_jogo_inexistente_devolve_404(cliente):
    assert cliente.get("/jogos/99999").status_code == 404


def test_recomendados_respeita_o_limite(cliente):
    assert len(cliente.get("/jogos/recomendados", params={"limite": 3}).json()) == 3
    assert cliente.get("/jogos/recomendados", params={"limite": -1}).status_code == 422
    assert cliente.get("/jogos/recomendados", params={"limite": 1000}).status_code == 422
