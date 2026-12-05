from fastapi import FastAPI
from routers import auth, catalogo, transacoes, conta, sincronismo

app = FastAPI(
    title="API - Loja de Jogos Mobile",
    description="Backend da loja de jogos digitais. Projeto A4.",
    version="1.0.0"
)

# ==========================================
# REGISTRO DOS ROUTERS (MÓDULOS DA API)
# ==========================================
app.include_router(auth.router)
app.include_router(catalogo.router)
app.include_router(transacoes.router)
app.include_router(transacoes.router_avaliacoes)
app.include_router(transacoes.router_devolucoes)
app.include_router(transacoes.router_biblioteca)
app.include_router(conta.router)
app.include_router(conta.router_apelidos)
app.include_router(sincronismo.router)


@app.get("/", tags=["Geral"])
def raiz():
    return {"status": "API da Loja de Jogos no ar!"}