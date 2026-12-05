#!/usr/bin/env bash
# Recria o banco de teste e converte as senhas de exemplo para BCrypt.
# Uso: tests/preparar_banco.sh [opções do cliente mysql, por exemplo: -uroot -p]
set -euo pipefail
cd "$(dirname "$0")/.."
mysql --default-character-set=utf8mb4 "$@" < bd/BC_Loja_Jogos_Mobile.sql
mysql --default-character-set=utf8mb4 "$@" < bd/Instancias_do_Banco_de_Dados_Mobile.sql > /dev/null
python rehash_senhas.py > /dev/null
echo "Banco recriado. Rode: python -m pytest"
