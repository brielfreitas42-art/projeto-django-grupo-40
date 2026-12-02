# Modelagem — Grupo 40: Bug Tracker

Esta entrega contém o app Django `bugs`, com o modelo `Bug`, migration inicial, admin e testes. O app é independente da configuração do projeto, para o líder integrar com a parte da API.

## Campos

| Campo | Tipo e regra |
| --- | --- |
| id | Identificador inteiro automático (`BigAutoField`) |
| titulo | Texto obrigatório de 5 a 200 caracteres, após remover espaços nas pontas |
| descricao | Texto obrigatório; não aceita somente espaços |
| sistema | Texto obrigatório de até 100 caracteres; não aceita somente espaços |
| tempo_estimado | Inteiro não negativo, em minutos. Padrão `0`: estimativa ainda não informada |
| severidade | `baixa`, `media`, `alta` ou `critica`. Padrão `media` |
| status | `novo`, `corrigindo`, `corrigido` ou `fechado`. Padrão `novo` |
| reportado_em | Data e hora automáticas da criação; não muda nas atualizações |

O campo `sistema` foi incluído porque o enunciado exige sua validação e seu filtro, embora ele não apareça na lista inicial de campos. A unidade de estimativa, os tamanhos e os valores padrão foram definidos no desenho aprovado da modelagem.

As opções também estão disponíveis em `Bug.Severidade` e `Bug.Status`. A listagem padrão usa `reportado_em` e `id` em ordem decrescente, exibindo primeiro os registros mais recentes.

## Como integrar no projeto Django

1. Instale o Django no ambiente virtual do projeto. Esta parte foi testada com Python 3.12.10 e Django 5.2.19; `requirements-modelagem.txt` limita os testes à série 5.2 LTS.
2. No `settings.py` do projeto do grupo, acrescente `"bugs.apps.BugsConfig"` à lista `INSTALLED_APPS`, mantendo os apps e configurações já existentes.
3. Na pasta que contém o `manage.py` criado pelo integrador, execute:

```sh
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Se o projeto já tiver um superusuário, não é necessário criar outro. Com a rota padrão do admin habilitada pelo integrador, acesse `/admin/` e abra **Bugs**.

No admin, os bugs têm listagem com os campos principais, busca por título/descrição/sistema e filtros por severidade/status/sistema. A data de criação aparece como somente leitura.

O diretório `tests/` não é a configuração de produção nem substitui o projeto do integrador. Ele existe para conferir a modelagem mesmo enquanto o projeto compartilhado ainda não foi criado. A modelagem usa os apps nativos de autenticação/admin do Django, sem criar outro modelo de usuário.

## Validações e contrato com a API

Os validators do modelo são executados por `full_clean()` e pelos formulários do admin. Como é padrão do Django, `save()` não chama `full_clean()` automaticamente. Em scripts que criam objetos diretamente, valide antes de salvar:

```python
from bugs.models import Bug

bug = Bug(
    titulo="Erro ao salvar pedido",
    descricao="O pedido não é salvo ao confirmar o formulário.",
    sistema="Loja virtual",
    tempo_estimado=30,
)
bug.full_clean()
bug.save()
```

A equipe da API deverá validar os dados de entrada no serializer, incluindo título com pelo menos cinco caracteres e sistema não vazio. O modelo não implementa rotas ou respostas HTTP.

Na validação do modelo, os espaços nas pontas do título são removidos, preservando os espaços internos. Estimativas fracionárias são rejeitadas antes da conversão do campo inteiro, evitando arredondamento silencioso.

O enunciado prevê `/api/bugs/`, filtros `?severidade=`, `?status=` e `?sistema=`, e a ação `POST /api/bugs/{id}/corrigir/`. A ação deverá mudar o status para `corrigido` e retornar 409 quando o bug estiver fechado. Isso pertence à implementação da API, não à migration nem ao admin.

## Como executar os testes isolados

Na raiz deste repositório, use um ambiente virtual com Python 3.12. No PowerShell, sem precisar ativar o ambiente:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-modelagem.txt
.\.venv\Scripts\python.exe -m django test --settings=tests.settings -v 2
.\.venv\Scripts\python.exe -m django check --settings=tests.settings
.\.venv\Scripts\python.exe -m django makemigrations --check --dry-run --settings=tests.settings
```

Em Linux/macOS, use `.venv/bin/python` no lugar de `.venv\Scripts\python.exe`.

Os testes usam SQLite em memória e cobrem persistência, defaults, validações, choices, estimativa zero/negativa/fracionária, data automática, ordenação, formulário, busca e filtros do admin. A migration inicial é aplicada na criação do banco de testes.

`Projeto`, `Desenvolvedor` e `Comentario` aparecem no documento como prévia da Entrega 2 e não fazem parte desta etapa.

## Referências

- [Tema do Grupo 40 no documento da turma](https://docs.google.com/document/d/1ULOwvVlCCKCV8mMq_2W9xoMcycaDqxS2Y9LNNdV08OM/edit).
- [Validação de modelos no Django 5.2](https://docs.djangoproject.com/en/5.2/ref/models/instances/#validating-objects).
- [Desenho aprovado](superpowers/specs/2026-12-02-modelagem-grupo40-design.md).
