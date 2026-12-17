# MySQL - Entrega 2

## Tecnologias utilizadas

- MySQL 8.0
- Docker Compose
- Django
- mysqlclient
- python-dotenv

## Configuracao

Copiar o arquivo de exemplo:

    cp .env.example .env

Inicializar o container:

    docker compose up -d

Verificar o funcionamento:

    docker compose ps

Criar o ambiente virtual:

    python -m venv venv
    source venv/bin/activate

Instalar as dependencias:

    pip install -r requirements.txt

Aplicar as migrations:

    python manage.py migrate

Verificar migrations pendentes:

    python manage.py makemigrations --check

Executar os testes:

    python manage.py test

Criar um superusuario:

    python manage.py createsuperuser

Inicializar o servidor:

    python manage.py runserver

## Decisoes tecnicas

- Docker: evita instalar o servidor MySQL na maquina.
- Volume: preserva os dados do banco.
- Healthcheck: verifica a disponibilidade do MySQL.
- utf8mb4: permite caracteres Unicode.
- Usuario comum: evita o uso de privilegios administrativos.
- Variaveis de ambiente: separam credenciais do codigo.
- Banco de testes: permite executar testes de maneira isolada.

## Seguranca

O arquivo .env, o ambiente virtual e o banco SQLite
nao devem ser enviados ao GitHub.

As senhas do .env.example sao ficticias.
