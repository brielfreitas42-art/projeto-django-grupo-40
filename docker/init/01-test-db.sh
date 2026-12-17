#!/bin/bash

# Interrompe a execucao caso ocorra algum erro
set -e

# Valida os nomes do banco e do usuario
if [[ ! "$MYSQL_DATABASE" =~ ^[a-zA-Z0-9_]+$ || ! "$MYSQL_USER" =~ ^[a-zA-Z0-9_]+$ ]]; then
    exit 1
fi

# Define o nome do banco temporario de testes
test_db="test_${MYSQL_DATABASE}"

# Escapa os caracteres especiais usados nos grants
test_db="${test_db//_/\\_}"

# Concede permissoes apenas sobre o banco de testes
# O root e usado exclusivamente na inicializacao
MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot <<SQL
GRANT ALL PRIVILEGES ON \`${test_db}\`.* TO '${MYSQL_USER}'@'%';
SQL
