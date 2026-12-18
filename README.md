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

Pré-requisitos: **Python 3**, **Docker** e **Docker Compose**.

1. Clone o repositório e acesse a pasta do projeto:

```bash
git clone https://github.com/brielfreitas42-art/projeto-django-grupo-40.git
cd projeto-django-grupo-40
```

2. Crie o arquivo `.env` a partir do modelo (ajuste as senhas localmente; o `.env` não sobe para o Git):

```bash
cp .env.example .env
```

3. Suba o banco MySQL 8.0 com Docker e confirme se o container está `healthy`:

```bash
docker compose up -d
docker compose ps
```

4. Crie e ative o ambiente virtual:

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```

5. Instale as dependências (incluindo `mysqlclient` e `python-dotenv`):

```bash
pip install -r requirements.txt
```

6. Aplique as migrations no MySQL e confirme que não há pendências:

```bash
python manage.py migrate
python manage.py makemigrations --check
```

7. Crie um superusuário local para acessar o Django Admin (`/admin/`):

```bash
python manage.py createsuperuser
```

8. Inicie o servidor local:

```bash
python manage.py runserver
```

A API fica disponível em `http://127.0.0.1:8000/api/bugs/`. Mais detalhes sobre a configuração do ambiente MySQL estão em `docs/mysql.md`.

## Modelagem dos bugs

Na Entrega 2, o banco passou a rodar em **MySQL 8.0** com 4 entidades: `Bug` (recurso principal), `Projeto`, `Desenvolvedor` e `Comentario`.

### Diagrama ER

```mermaid
erDiagram
    PROJETO |o--o{ BUG : agrupa
    BUG }o--o{ DESENVOLVEDOR : atribuido
    BUG ||--o{ COMENTARIO : recebe
    DESENVOLVEDOR ||--o{ COMENTARIO : escreve
    PROJETO {
        bigint id PK
        varchar nome UK
        text descricao
        boolean ativo
        datetime criado_em
    }
    BUG {
        bigint id PK
        bigint projeto_id FK
        varchar titulo
        text descricao
        varchar sistema
        int tempo_estimado
        varchar severidade
        varchar status
        datetime reportado_em
    }
    DESENVOLVEDOR {
        bigint id PK
        varchar nome
        varchar email UK
        boolean ativo
        datetime cadastrado_em
    }
    COMENTARIO {
        bigint id PK
        bigint bug_id FK
        bigint autor_id FK
        text texto
        boolean interno
        datetime criado_em
        datetime atualizado_em
    }
```

### Entidades e campos

**`Bug`** (ordenação padrão: `-reportado_em`, `-id`)

| Campo | Tipo | Regras |
| --- | --- | --- |
| `id` | BigAutoField (PK) | Gerado automaticamente (somente leitura) |
| `titulo` | CharField (200) | Obrigatório, mínimo de 5 caracteres |
| `descricao` | TextField | Obrigatório |
| `sistema` | CharField (100) | Obrigatório, indica onde ocorreu a falha |
| `tempo_estimado` | PositiveIntegerField | Estimativa em minutos (padrão `0`) |
| `severidade` | CharField (choices) | `baixa`, `media` (padrão), `alta` ou `critica` |
| `status` | CharField (choices) | `novo` (padrão), `corrigindo`, `corrigido` ou `fechado` |
| `projeto` | ForeignKey (`Projeto`) | Opcional (`null=True`, `blank=True`), `on_delete=PROTECT` |
| `desenvolvedores` | ManyToManyField (`Desenvolvedor`) | Opcional (`blank=True`), tabela intermediária `bugs_bug_desenvolvedores` |
| `reportado_em` | DateTimeField | Gerado automaticamente (somente leitura) |

**`Projeto`** (ordenação padrão: `nome`)

| Campo | Tipo | Regras |
| --- | --- | --- |
| `id` | BigAutoField (PK) | Gerado automaticamente (somente leitura) |
| `nome` | CharField (100) | Obrigatório e único (`unique=True`) |
| `descricao` | TextField | Opcional (`blank=True`) |
| `ativo` | BooleanField | Padrão `True` |
| `criado_em` | DateTimeField | Gerado automaticamente (somente leitura) |

**`Desenvolvedor`** (ordenação padrão: `nome`, `id`)

| Campo | Tipo | Regras |
| --- | --- | --- |
| `id` | BigAutoField (PK) | Gerado automaticamente (somente leitura) |
| `nome` | CharField (100) | Obrigatório |
| `email` | EmailField | Obrigatório e único (`unique=True`) |
| `ativo` | BooleanField | Padrão `True` |
| `cadastrado_em` | DateTimeField | Gerado automaticamente (somente leitura) |

**`Comentario`** (ordenação padrão: `criado_em`, `id`)

| Campo | Tipo | Regras |
| --- | --- | --- |
| `id` | BigAutoField (PK) | Gerado automaticamente (somente leitura) |
| `bug` | ForeignKey (`Bug`) | Obrigatório, `on_delete=CASCADE` |
| `autor` | ForeignKey (`Desenvolvedor`) | Obrigatório, `on_delete=PROTECT` |
| `texto` | TextField | Obrigatório |
| `interno` | BooleanField | Padrão `False` |
| `criado_em` | DateTimeField | Gerado automaticamente (somente leitura) |
| `atualizado_em` | DateTimeField | Atualizado automaticamente (`auto_now=True`) |

### Relacionamentos e regras de exclusão

| Relação | Tipo | `related_name` | `on_delete` | Motivo |
| --- | --- | --- | --- | --- |
| `Bug.projeto` -> `Projeto` | 1:N (`ForeignKey`) | `bugs` | `PROTECT` | Impede excluir um projeto enquanto houver bugs vinculados a ele. |
| `Bug.desenvolvedores` <-> `Desenvolvedor` | N:N (`ManyToManyField`) | `bugs` | Tabela intermediária | Permite atribuir vários desenvolvedores a um bug; ao remover um lado, só os vínculos são apagados. |
| `Comentario.bug` -> `Bug` | 1:N (`ForeignKey`) | `comentarios` | `CASCADE` | Comentários só existem dentro de um bug, então são removidos junto com ele. |
| `Comentario.autor` -> `Desenvolvedor` | 1:N (`ForeignKey`) | `comentarios` | `PROTECT` | Preserva a autoria do histórico; em vez de apagar, o desenvolvedor pode ser desativado (`ativo=False`). |

### Evidências no DBeaver

**Tabelas criadas no MySQL (`bugtracker_db`):**

![Tabelas no DBeaver](docs/dbeaver-tabelas.png)

**Diagrama ER gerado pelo DBeaver (*View Diagram*):**

![Diagrama ER no DBeaver](docs/dbeaver-diagrama.png)

## Endpoints

### Bugs (`/api/bugs/`)

| Verbo | Rota | Descrição | Status |
| --- | --- | --- | --- |
| `GET` | `/api/bugs/` | Lista os bugs (filtros: `?severidade=`, `?status=`, `?sistema=`, `?projeto=`, `?desenvolvedor=`) | `200` |
| `POST` | `/api/bugs/` | Cria um novo bug (aceita `projeto` e `desenvolvedores`) | `201` / `400` |
| `GET` | `/api/bugs/{id}/` | Detalha um bug pelo ID | `200` / `404` |
| `PUT` | `/api/bugs/{id}/` | Substitui todos os campos de um bug | `200` / `400` / `404` |
| `PATCH` | `/api/bugs/{id}/` | Atualiza parcialmente um bug | `200` / `400` / `404` |
| `DELETE` | `/api/bugs/{id}/` | Remove um bug (remove comentários vinculados via `CASCADE`) | `204` / `404` |
| `POST` | `/api/bugs/{id}/corrigir/` | Muda o status para `corrigido` (retorna `409` se estiver `fechado`) | `200` / `404` / `409` |
| `GET` | `/api/bugs/resumo/` | Retorna o total de bugs e a contagem por status | `200` |

### Projetos (`/api/projetos/`)

| Verbo | Rota | Descrição | Status |
| --- | --- | --- | --- |
| `GET` | `/api/projetos/` | Lista os projetos cadastrados | `200` |
| `POST` | `/api/projetos/` | Cadastra um novo projeto | `201` / `400` |
| `GET` | `/api/projetos/{id}/` | Detalha um projeto pelo ID | `200` / `404` |
| `PUT` / `PATCH` | `/api/projetos/{id}/` | Atualiza um projeto | `200` / `400` / `404` |
| `DELETE` | `/api/projetos/{id}/` | Remove um projeto (retorna `409` se houver bugs vinculados) | `204` / `404` / `409` |

### Desenvolvedores (`/api/desenvolvedores/`)

| Verbo | Rota | Descrição | Status |
| --- | --- | --- | --- |
| `GET` | `/api/desenvolvedores/` | Lista os desenvolvedores cadastrados | `200` |
| `POST` | `/api/desenvolvedores/` | Cadastra um novo desenvolvedor | `201` / `400` |
| `GET` | `/api/desenvolvedores/{id}/` | Detalha um desenvolvedor pelo ID | `200` / `404` |
| `PUT` / `PATCH` | `/api/desenvolvedores/{id}/` | Atualiza um desenvolvedor | `200` / `400` / `404` |
| `DELETE` | `/api/desenvolvedores/{id}/` | Remove um desenvolvedor (retorna `409` se houver comentários vinculados) | `204` / `404` / `409` |

### Comentários (`/api/comentarios/`)

| Verbo | Rota | Descrição | Status |
| --- | --- | --- | --- |
| `GET` | `/api/comentarios/` | Lista os comentários dos bugs | `200` |
| `POST` | `/api/comentarios/` | Cria um comentário vinculado a um bug e a um autor | `201` / `400` |
| `GET` | `/api/comentarios/{id}/` | Detalha um comentário pelo ID | `200` / `404` |
| `PUT` / `PATCH` | `/api/comentarios/{id}/` | Atualiza um comentário | `200` / `400` / `404` |
| `DELETE` | `/api/comentarios/{id}/` | Remove um comentário | `204` / `404` |

## Exemplos de requisição e resposta

### Criar projeto (`POST /api/projetos/`)

Requisição:

```json
{
  "nome": "Loja Virtual",
  "descricao": "Plataforma principal de e-commerce.",
  "ativo": true
}
```

Resposta (`201 Created`):

```json
{
  "id": 1,
  "nome": "Loja Virtual",
  "descricao": "Plataforma principal de e-commerce.",
  "ativo": true,
  "criado_em": "2026-12-17T10:00:00-03:00"
}
```

### Criar desenvolvedor (`POST /api/desenvolvedores/`)

Requisição:

```json
{
  "nome": "Ana Souza",
  "email": "ana.souza@equipe.dev",
  "ativo": true
}
```

Resposta (`201 Created`):

```json
{
  "id": 1,
  "nome": "Ana Souza",
  "email": "ana.souza@equipe.dev",
  "ativo": true,
  "cadastrado_em": "2026-12-17T10:05:00-03:00"
}
```

### Criar bug com relacionamentos (`POST /api/bugs/`)

Requisição:

```json
{
  "titulo": "Erro ao finalizar checkout",
  "descricao": "A tela trava ao gerar o pagamento via PIX.",
  "sistema": "Pagamentos",
  "tempo_estimado": 120,
  "severidade": "alta",
  "projeto": 1,
  "desenvolvedores": [1]
}
```

Resposta (`201 Created`):

```json
{
  "id": 1,
  "titulo": "Erro ao finalizar checkout",
  "descricao": "A tela trava ao gerar o pagamento via PIX.",
  "sistema": "Pagamentos",
  "tempo_estimado": 120,
  "severidade": "alta",
  "status": "novo",
  "projeto": 1,
  "desenvolvedores": [1],
  "reportado_em": "2026-12-17T10:10:00-03:00"
}
```

### Listar bugs com filtros (`GET /api/bugs/?projeto=1&desenvolvedor=1&severidade=alta`)

Resposta (`200 OK`):

```json
[
  {
    "id": 1,
    "titulo": "Erro ao finalizar checkout",
    "descricao": "A tela trava ao gerar o pagamento via PIX.",
    "sistema": "Pagamentos",
    "tempo_estimado": 120,
    "severidade": "alta",
    "status": "novo",
    "projeto": 1,
    "desenvolvedores": [1],
    "reportado_em": "2026-12-17T10:10:00-03:00"
  }
]
```

### Criar comentário (`POST /api/comentarios/`)

Requisição:

```json
{
  "bug": 1,
  "autor": 1,
  "texto": "Reproduzido em ambiente de homologação.",
  "interno": false
}
```

Resposta (`201 Created`):

```json
{
  "id": 1,
  "bug": 1,
  "autor": 1,
  "texto": "Reproduzido em ambiente de homologação.",
  "interno": false,
  "criado_em": "2026-12-17T10:15:00-03:00",
  "atualizado_em": "2026-12-17T10:15:00-03:00"
}
```

### Marcar bug como corrigido (`POST /api/bugs/1/corrigir/`)

Resposta (`200 OK`):

```json
{
  "id": 1,
  "titulo": "Erro ao finalizar checkout",
  "descricao": "A tela trava ao gerar o pagamento via PIX.",
  "sistema": "Pagamentos",
  "tempo_estimado": 120,
  "severidade": "alta",
  "status": "corrigido",
  "projeto": 1,
  "desenvolvedores": [1],
  "reportado_em": "2026-12-17T10:10:00-03:00"
}
```

Se o bug já estiver com `status` igual a `fechado`, a API retorna `409 Conflict`:

```json
{
  "erro": "Não é possível corrigir um bug fechado."
}
```

### Tentativa de exclusão protegida (`DELETE /api/projetos/1/` ou `DELETE /api/desenvolvedores/1/`)

Quando o registro está em uso (`on_delete=PROTECT`), a API impede a remoção e retorna `409 Conflict`:

```json
{
  "erro": "Não é possível excluir um projeto que possui bugs vinculados."
}
```

Para desenvolvedores com comentários vinculados:

```json
{
  "erro": "Não é possível excluir um desenvolvedor que possui comentários vinculados."
}
```

## Testes

Os testes automatizados ficam em `bugs/tests/` (cobrindo model, admin, CRUD, validações, erros, filtros e ação de corrigir). Para executar:

```bash
python manage.py test
```

Consulte também `docs/modelagem.md` para detalhes da modelagem do app `bugs`.
