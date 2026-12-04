# Bug Tracker - Grupo 40

API REST feita com Django e Django REST Framework para registrar e acompanhar defeitos em sistemas de software.

**Integrantes:**
- David Vinicius Soares Lima
- Felipe Madison da Silva Veloso
- Gabriel Santos Freitas
- Marcos José Chagas Carneiro
- Nairon Diniz de Sousa

## Sobre o projeto

O projeto resolve o controle de bugs de uma equipe de desenvolvimento. Pela API é possível cadastrar defeitos informando título, descrição, sistema afetado, tempo estimado e severidade, além de listar com filtros, atualizar o andamento e marcar um bug como corrigido respeitando a regra de não alterar bugs já fechados.

## Como instalar e rodar

Clone o repositório e acesse a pasta do projeto:

```bash
git clone [https://github.com/brielfreitas42-art/projeto-django-grupo-40.git](https://github.com/brielfreitas42-art/projeto-django-grupo-40.git)
cd projeto-django-grupo-40
```

Crie e ative o ambiente virtual:

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Aplique as migrations e inicie o servidor local:

```bash
python manage.py migrate
python manage.py runserver
```

A API fica disponível em `http://127.0.0.1:8000/api/bugs/`.

Para acessar o painel administrativo (`/admin/`), crie um superusuário local:

```bash
python manage.py createsuperuser
```

## Modelo principal (`Bug`)

| Campo | Tipo | Regras |
| --- | --- | --- |
| `id` | Integer | Gerado automaticamente (somente leitura) |
| `titulo` | String (até 200) | Obrigatório, mínimo de 5 caracteres |
| `descricao` | Text | Obrigatório |
| `sistema` | String (até 100) | Obrigatório, não pode ser vazio |
| `tempo_estimado` | Integer (>= 0) | Estimativa em minutos (padrão `0`) |
| `severidade` | String | `baixa`, `media` (padrão), `alta` ou `critica` |
| `status` | String | `novo` (padrão), `corrigindo`, `corrigido` ou `fechado` |
| `reportado_em` | DateTime | Gerado automaticamente (somente leitura) |
