from rest_framework import status

from bugs.models import Bug
from bugs.tests.base import BaseAPITestCase


class CrudBugTests(BaseAPITestCase):
    """Verbos HTTP e status de sucesso (200, 201, 204)."""

    def setUp(self):
        self.bug = self.criar_bug()

    def test_get_lista_retorna_200(self):
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(self.itens(resposta)), 1)

    def test_get_lista_vazia_retorna_200(self):
        Bug.objects.all().delete()
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(self.itens(resposta), [])

    def test_post_cria_bug_retorna_201(self):
        resposta = self.client.post(self.url_lista, self.payload_valido(), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Bug.objects.count(), 2)
        self.assertEqual(resposta.data["status"], "novo")
        self.assertIn("id", resposta.data)
        self.assertIn("reportado_em", resposta.data)

    def test_post_ignora_campos_somente_leitura(self):
        dados = self.payload_valido(id=999, reportado_em="2000-01-01T00:00:00Z")
        resposta = self.client.post(self.url_lista, dados, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(resposta.data["id"], 999)
        self.assertFalse(resposta.data["reportado_em"].startswith("2000"))

    def test_get_detalhe_retorna_200(self):
        resposta = self.client.get(self.url_detalhe(self.bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["id"], self.bug.pk)
        self.assertEqual(resposta.data["titulo"], "Erro no login")

    def test_put_substitui_bug_retorna_200(self):
        dados = self.payload_valido(titulo="Titulo totalmente novo", status="corrigindo")
        resposta = self.client.put(self.url_detalhe(self.bug.pk), dados, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.bug.refresh_from_db()
        self.assertEqual(self.bug.titulo, "Titulo totalmente novo")
        self.assertEqual(self.bug.sistema, "Aplicativo")
        self.assertEqual(self.bug.status, Bug.Status.CORRIGINDO)

    def test_patch_altera_so_o_enviado_retorna_200(self):
        resposta = self.client.patch(
            self.url_detalhe(self.bug.pk), {"severidade": "critica"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.bug.refresh_from_db()
        self.assertEqual(self.bug.severidade, Bug.Severidade.CRITICA)
        self.assertEqual(self.bug.titulo, "Erro no login")  # não mudou

    def test_delete_remove_bug_retorna_204(self):
        resposta = self.client.delete(self.url_detalhe(self.bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Bug.objects.filter(pk=self.bug.pk).exists())

    def test_delete_nao_aceita_corpo_e_nao_retorna_conteudo(self):
        resposta = self.client.delete(self.url_detalhe(self.bug.pk))
        self.assertFalse(resposta.content)
