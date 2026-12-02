# Modelagem do Grupo 40 — Bug Tracker

Estado: aprovado pelo usuário em 02/12/2026, com autorização para implementar e publicar branch/PR.

## Objetivo e limites

Entregar a parte de modelagem atribuída a Felipe: app Django `bugs`, modelo, migration inicial, cadastro no admin e testes focados nessa parte. Manter a solução no nível do curso e pronta para o líder integrar.

Fonte: https://docs.google.com/document/d/1ULOwvVlCCKCV8mMq_2W9xoMcycaDqxS2Y9LNNdV08OM/edit

O repositório foi conferido em 02/12/2026, na main `db66b3964e9ffca2c16c966a7009b1f588cf9d3c`: só contém README e .gitignore. Não há código, migrations, dependências ou configuração Django para reutilizar.

## Abordagens consideradas

1. **App independente**, escolhido pelo usuário em 02/12/2026: entrega a modelagem sem definir a configuração compartilhada do grupo; exige que o líder inclua o app no projeto Django.
2. **Base Django completa com o app**: permitiria abrir o admin imediatamente, mas definiria configurações compartilhadas que pertencem à integração do grupo. Não foi escolhida.

## Modelo proposto

Classe `Bug`, em `bugs/models.py`:

| Campo | Definição proposta |
| --- | --- |
| id | BigAutoField automático |
| titulo | CharField, até 200 caracteres, mínimo de 5 e rejeição de texto formado só por espaços |
| descricao | TextField obrigatório |
| sistema | CharField obrigatório, até 100 caracteres, rejeita texto formado só por espaços |
| tempo_estimado | PositiveIntegerField, em minutos, padrão 0 para estimativa ainda não informada |
| severidade | Choices: baixa, media, alta, critica; padrão media |
| status | Choices: novo, corrigindo, corrigido, fechado; padrão novo |
| reportado_em | DateTimeField preenchido automaticamente na criação |

As definições de tamanho, unidade de tempo e valores padrão são propostas de implementação, pois o enunciado não as define. O campo `sistema` será incluído porque é exigido na validação e no filtro, embora tenha sido omitido da lista de campos.

Usar os validadores e choices do próprio Django. Não sobrescrever `save()`: a validação ocorre no admin/ModelForm e em `full_clean()`; a equipe da API deverá manter as validações exigidas no serializer. Ordenar os registros do mais recente para o mais antigo e usar o título na representação textual.

## Admin e migration

- Registrar `Bug` com título, sistema, severidade, status, estimativa e data na listagem.
- Permitir busca por título, descrição e sistema; filtros por sistema, severidade e status.
- Exibir `reportado_em` como somente leitura.
- Gerar `bugs/migrations/0001_initial.py` pelo Django e conferir que não há migrations pendentes.

## Arquivos e integração

- `bugs/`: AppConfig, model, admin, migration e testes.
- `tests/`: configuração mínima exclusivamente para executar os testes do app e verificar o admin sem criar o projeto compartilhado.
- `requirements-modelagem.txt`: Django 5.2 LTS como dependência de teste; alinhar a versão com o líder antes da integração se o grupo adotar outra série.
- `docs/modelagem.md`: contrato dos campos e instruções para integração, migrations e testes.
- README: apontar para as instruções da modelagem.

O líder adicionará `bugs.apps.BugsConfig` a `INSTALLED_APPS` e executará `python manage.py migrate`. Não serão incluídos banco de dados, credenciais, ambiente virtual ou arquivos gerados de análise nos commits.

## Verificação e commits

Conferir criação e persistência de um bug válido; valores padrão; título curto ou só com espaços; sistema vazio ou só com espaços; estimativa negativa; choices inválidos; data automática; registro, formulário e configurações do admin. Aplicar migrations em SQLite de teste e executar a checagem de migrations pendentes.

Commits propostos, com a identidade Git existente e verificada de Felipe:

1. `feat(modelagem): adiciona modelo Bug e migracao inicial`, incluindo testes do modelo e configuração isolada de teste.
2. `feat(admin): configura cadastro de bugs e documenta integracao`, incluindo testes do admin e instruções.

Trabalhar na branch `codex/modelagem-grupo-40` e abrir PR para revisão do líder. O merge e o envio da entrega permanecem com o líder, conforme a divisão de papéis.

## Fora desta etapa

Serializers, views, rotas da API e sua ação de corrigir pertencem à equipe da API. O contrato informado é `POST /api/bugs/{id}/corrigir/`, com status 409 quando o bug estiver fechado.

Projeto, Desenvolvedor e Comentario aparecem apenas como prévia da Entrega 2 no documento fornecido; não serão criados agora. Não é necessário front-end para entregar a modelagem. O documento geral da entrega (inclusive sua seção 4.2) não foi fornecido, portanto requisitos adicionais desse documento não estão confirmados.
