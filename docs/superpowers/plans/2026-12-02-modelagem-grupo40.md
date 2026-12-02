# Modelagem Grupo 40 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Entregar o app independente `bugs`, com modelo, migration, admin e testes, para o líder integrar.

**Architecture:** App reutilizável, sem projeto Django compartilhado. Configuração em `tests/` serve apenas para executar testes e conferir o admin. A API será implementada pelo responsável dessa parte.

**Tech Stack:** Python 3.12, Django 5.2 LTS, unittest/TestCase do Django, SQLite em memória nos testes.

**Spec:** `docs/superpowers/specs/2026-12-02-modelagem-grupo40-design.md` (aprovado em 02/12/2026).

## Global Constraints

- App `bugs` independente; não criar projeto compartilhado, serializers, views, endpoints ou front-end.
- Título: até 200 caracteres, mínimo 5, rejeitar somente espaços. Sistema: até 100, obrigatório, rejeitar somente espaços.
- Estimativa inteira em minutos, mínimo 0, padrão 0. Severidade padrão `media`, status padrão `novo`.
- Choices de severidade: `baixa`, `media`, `alta`, `critica`; status: `novo`, `corrigindo`, `corrigido`, `fechado`.
- `reportado_em` automático, `BigAutoField` como ID, título em `__str__`, ordem decrescente de data e ID.
- Não sobrescrever `save()`; documentar validação em `full_clean()`/ModelForm e o contrato com a equipe da API.
- Branch `codex/modelagem-grupo-40`, commits com identidade já verificada de Felipe; PR para o líder, sem merge.

## Review Focus

- Título só com espaços deve falhar: `BugModelTests.test_titulo_invalido` e formulário do admin.
- Sistema só com espaços deve falhar: `BugModelTests.test_sistema_invalido` e formulário do admin.
- Zero minutos deve ser aceito e valores negativos recusados: `BugModelTests.test_estimativa`.
- Valores fora dos choices devem falhar sem bloquear os quatro estados válidos: `BugModelTests.test_choices`.
- Criação automática e readonly no admin: `BugModelTests.test_data_automatica` e `BugAdminTests.test_data_somente_leitura`.

## Arquivos

- `bugs/__init__.py`, `apps.py`, `models.py`: registro do app e definição de `Bug`.
- `bugs/migrations/__init__.py`, `0001_initial.py`: schema gerado pelo Django.
- `bugs/admin.py`: cadastro e configuração de `BugAdmin`.
- `bugs/tests/test_models.py`, `test_admin.py`, `__init__.py`: testes dos dois entregáveis.
- `tests/__init__.py`, `settings.py`, `urls.py`: configuração isolada de teste.
- `requirements-modelagem.txt`: somente `Django>=5.2,<5.3`.
- `docs/modelagem.md` e README: contrato e passos para integração.

### Task 1: Modelo e migration inicial

**Interfaces:** produz `bugs.models.Bug`, `bugs.apps.BugsConfig` e migration inicial. Configuração de teste usa `tests.settings` e não depende de `manage.py` do grupo.

- [x] Criar ambiente virtual ignorado e instalar a dependência de teste do arquivo requirements.
- [x] Criar app/configuração mínima e teste de registro antes do modelo: `assertIn('bug', apps.get_app_config('bugs').models)`.
- [x] Executar `.venv/Scripts/python.exe -m django test bugs.tests.test_models --settings=tests.settings -v 2`; conferir falha por modelo ainda ausente.
- [x] Implementar `Bug` com os campos e valores da spec. Adicionar testes de persistência, defaults, validações, choices, data e ordenação.
- [x] Gerar migration com `.venv/Scripts/python.exe -m django makemigrations bugs --settings=tests.settings`.
- [x] Executar testes do modelo e `makemigrations --check --dry-run --settings=tests.settings`; esperar suite verde e `No changes detected`.
- [x] Commit `feat(modelagem): adiciona modelo Bug e migracao inicial`, incluindo configuração e testes.

### Task 2: Admin e integração

**Interfaces:** consome `Bug` da Task 1; produz registro em `admin.site`, documentação de integração e comandos reprodutíveis.

- [x] Criar teste de registro antes do admin: `assertIn(Bug, admin.site._registry)`; executar o teste e conferir falha.
- [x] Registrar `BugAdmin`: listagem com ID e campos da spec, filtros por severidade/status/sistema, busca por título/descrição/sistema e data readonly.
- [x] Testar configurações e formulário real do admin, incluindo título curto e sistema vazio.
- [x] Documentar unidade de estimativa, defaults, validators, instalação do app e migrations; separar claramente os comandos de teste da configuração compartilhada do líder.
- [x] Executar `.venv/Scripts/python.exe -m django test --settings=tests.settings -v 2`, `check` e `makemigrations --check --dry-run`; esperar testes sem falhas, sistema sem problemas e migrations sem diferenças.
- [x] Commit `feat(admin): configura cadastro de bugs e documenta integracao`.

## Fechamento

- [ ] Revisão independente de toda a branch; resolver achados relevantes com testes.
- [ ] Reconfirmar autor dos commits, ausência de arquivos sensíveis e alterações da main antes de publicar.
- [ ] Push da branch e PR para `main`, com escopo e resultados dos testes.
- [ ] Atualizar memória local com fatos, decisões, links e próximos passos.

Execução: nativa nesta sessão, com revisão independente ao final. A autorização explícita do usuário para implementar e publicar o escopo aprovado é preservada; não solicitar novamente autorização para as mesmas ações.
