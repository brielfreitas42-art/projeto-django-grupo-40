from rest_framework.test import APITestCase

from bugs.models import Bug


class BaseAPITestCase(APITestCase):
    """Utilitários compartilhados pelos testes de qualidade da API."""

    url_lista = "/api/bugs/"

    def url_detalhe(self, pk):
        return f"/api/bugs/{pk}/"

    def url_corrigir(self, pk):
        return f"/api/bugs/{pk}/corrigir/"

    def criar_bug(self, **extra):
        dados = {
            "titulo": "Erro no login",
            "descricao": "O sistema não permite entrar.",
            "sistema": "Portal Web",
            "severidade": Bug.Severidade.MEDIA,
            "status": Bug.Status.NOVO,
        }
        dados.update(extra)
        return Bug.objects.create(**dados)

    def payload_valido(self, **extra):
        dados = {
            "titulo": "Falha ao salvar",
            "descricao": "Ao salvar o formulário aparece erro 500.",
            "sistema": "Aplicativo",
            "severidade": "alta",
        }
        dados.update(extra)
        return dados

    def itens(self, response):
        """Devolve a lista de itens, com ou sem paginação."""
        dados = response.data
        return dados["results"] if isinstance(dados, dict) else dados
