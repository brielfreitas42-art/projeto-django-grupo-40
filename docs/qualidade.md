Resultado da execução

Na primeira rodada (API do PR #3, versão inicial) 36 dos 48 testes novos passaram e 12 falharam,
revelando: ausência da rota de detalhe, ausência da rota resumo, uso de fields="__all__" e
config/urls.py sem include da API.

Após a correção publicada pelo responsável pela API, a suíte completa passou:
Ran 72 tests ... OK. Os testes passaram a validar também: detalhe, PUT, PATCH, DELETE,
resumo e serializer com campos explícitos.

