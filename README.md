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
git clone [https://github.com/brielfreitas42-art/projeto-django-grupo-40.git](https://github.com/brielfreitas42-art/projeto-django-grupo-40.git)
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

## Endpoints

| Verbo | Rota | Descrição | Status |
| --- | --- | --- | --- |
| `GET` | `/api/bugs/` | Lista os bugs (filtros: `?severidade=`, `?status=`, `?sistema=`) | `200` |
| `POST` | `/api/bugs/` | Cria um novo bug | `201` / `400` |
| `GET` | `/api/bugs/{id}/` | Detalha um bug pelo ID | `200` / `404` |
| `PUT` | `/api/bugs/{id}/` | Substitui todos os campos de um bug | `200` / `400` / `404` |
| `PATCH` | `/api/bugs/{id}/` | Atualiza parcialmente um bug | `200` / `400` / `404` |
| `DELETE` | `/api/bugs/{id}/` | Remove um bug | `204` / `404` |
| `POST` | `/api/bugs/{id}/corrigir/` | Muda o status para `corrigido` (retorna `409` se estiver `fechado`) | `200` / `404` / `409` |
| `GET` | `/api/bugs/resumo/` | Rota auxiliar com resumo dos bugs cadastrados | `200` |

## Exemplos de requisição e resposta

### Listar bugs (`GET /api/bugs/`)

Também aceita filtros por query string, por exemplo: `GET /api/bugs/?severidade=alta&status=novo&sistema=Pagamentos`.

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
    "reportado_em": "2026-12-04T11:30:00-03:00"
  }
]
```

### Criar bug (`POST /api/bugs/`)

Requisição:

```json
{
  "titulo": "Erro ao finalizar checkout",
  "descricao": "A tela trava ao gerar o pagamento via PIX.",
  "sistema": "Pagamentos",
  "tempo_estimado": 120,
  "severidade": "alta"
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
  "reportado_em": "2026-12-04T11:30:00-03:00"
}
```

### Detalhar bug (`GET /api/bugs/1/`)

Resposta (`200 OK`):

```json
{
  "id": 1,
  "titulo": "Erro ao finalizar checkout",
  "descricao": "A tela trava ao gerar o pagamento via PIX.",
  "sistema": "Pagamentos",
  "tempo_estimado": 120,
  "severidade": "alta",
  "status": "novo",
  "reportado_em": "2026-12-04T11:30:00-03:00"
}
```

### Substituir bug (`PUT /api/bugs/1/`)

Requisição:

```json
{
  "titulo": "Erro ao finalizar checkout no PIX",
  "descricao": "Timeout na comunicação com o gateway ao gerar QR Code.",
  "sistema": "Pagamentos",
  "tempo_estimado": 90,
  "severidade": "critica",
  "status": "corrigindo"
}
```

Resposta (`200 OK`):

```json
{
  "id": 1,
  "titulo": "Erro ao finalizar checkout no PIX",
  "descricao": "Timeout na comunicação com o gateway ao gerar QR Code.",
  "sistema": "Pagamentos",
  "tempo_estimado": 90,
  "severidade": "critica",
  "status": "corrigindo",
  "reportado_em": "2026-12-04T11:30:00-03:00"
}
```

### Atualizar parcialmente (`PATCH /api/bugs/1/`)

Requisição:

```json
{
  "tempo_estimado": 60,
  "status": "corrigindo"
}
```

Resposta (`200 OK`):

```json
{
  "id": 1,
  "titulo": "Erro ao finalizar checkout no PIX",
  "descricao": "Timeout na comunicação com o gateway ao gerar QR Code.",
  "sistema": "Pagamentos",
  "tempo_estimado": 60,
  "severidade": "critica",
  "status": "corrigindo",
  "reportado_em": "2026-12-04T11:30:00-03:00"
}
```

### Marcar como corrigido (`POST /api/bugs/1/corrigir/`)

Resposta (`200 OK`):

```json
{
  "id": 1,
  "titulo": "Erro ao finalizar checkout no PIX",
  "descricao": "Timeout na comunicação com o gateway ao gerar QR Code.",
  "sistema": "Pagamentos",
  "tempo_estimado": 60,
  "severidade": "critica",
  "status": "corrigido",
  "reportado_em": "2026-12-04T11:30:00-03:00"
}
```

Se o bug já estiver com `status` igual a `fechado`, a API retorna `409 Conflict`:

```json
{
  "erro": "Não é possível corrigir um bug fechado."
}
```

### Remover bug (`DELETE /api/bugs/1/`)

Resposta: `204 No Content` (sem corpo).

## Testes

Os testes automatizados ficam em `bugs/tests/` (cobrindo model, admin, CRUD, validações, erros, filtros e ação de corrigir). Para executar:

```bash
python manage.py test
```

Consulte também `docs/modelagem.md` para detalhes da modelagem do app `bugs`.
