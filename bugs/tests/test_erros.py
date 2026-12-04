from rest_framework import status

from bugs.models import Bug
from bugs.tests.base import BaseAPITestCase


class ErrosBugTests(BaseAPITestCase):
    """400 (dados inválidos), 404 (id inexistente) e 405 (verbo não permitido)."""

    ID_INEXISTENTE = 999999

    def setUp(self):
        self.bug = self.criar_bug()

    # ---------- 400: validações ----------
    def test_titulo_com_menos_de_5_caracteres_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(titulo="abcd"), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("titulo", resposta.data)

    def test_titulo_com_exatamente_5_caracteres_e_aceito(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(titulo="abcde"), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

    def test_titulo_so_com_espacos_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(titulo="        "), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_sistema_vazio_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(sistema=""), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("sistema", resposta.data)

    def test_sistema_so_com_espacos_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(sistema="   "), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_campos_obrigatorios_ausentes_retornam_400(self):
        resposta = self.client.post(self.url_lista, {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ("titulo", "descricao", "sistema"):
            self.assertIn(campo, resposta.data)

    def test_severidade_invalida_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(severidade="urgentissima"), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("severidade", resposta.data)

    def test_status_invalido_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(status="inexistente"), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_tempo_estimado_negativo_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(tempo_estimado=-1), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_put_incompleto_retorna_400(self):
        resposta = self.client.put(
            self.url_detalhe(self.bug.pk), {"titulo": "Somente titulo"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_com_titulo_curto_retorna_400(self):
        resposta = self.client.patch(
            self.url_detalhe(self.bug.pk), {"titulo": "ab"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.bug.refresh_from_db()
        self.assertEqual(self.bug.titulo, "Erro no login")

    def test_mensagens_de_erro_estao_em_portugues(self):
        resposta = self.client.post(
            self.url_lista, self.payload_valido(titulo="abc"), format="json"
        )
        texto = " ".join(str(m) for m in resposta.data["titulo"]).lower()
        self.assertNotIn("ensure this field", texto)
        self.assertNotIn("at least", texto)

    def test_json_malformado_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, "{titulo: sem aspas", content_type="application/json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    # ---------- 404 ----------
    def test_get_id_inexistente_retorna_404(self):
        resposta = self.client.get(self.url_detalhe(self.ID_INEXISTENTE))
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_id_inexistente_retorna_404(self):
        resposta = self.client.put(
            self.url_detalhe(self.ID_INEXISTENTE), self.payload_valido(), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_id_inexistente_retorna_404(self):
        resposta = self.client.patch(
            self.url_detalhe(self.ID_INEXISTENTE), {"sistema": "X"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_id_inexistente_retorna_404(self):
        resposta = self.client.delete(self.url_detalhe(self.ID_INEXISTENTE))
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_corrigir_id_inexistente_retorna_404(self):
        resposta = self.client.post(self.url_corrigir(self.ID_INEXISTENTE))
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- 405 ----------
    def test_put_na_lista_retorna_405(self):
        resposta = self.client.put(self.url_lista, self.payload_valido(), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_patch_na_lista_retorna_405(self):
        resposta = self.client.patch(self.url_lista, {"sistema": "X"}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_delete_na_lista_retorna_405(self):
        resposta = self.client.delete(self.url_lista)
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_post_no_detalhe_retorna_405(self):
        resposta = self.client.post(
            self.url_detalhe(self.bug.pk), self.payload_valido(), format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_get_em_corrigir_retorna_405(self):
        resposta = self.client.get(self.url_corrigir(self.bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_delete_em_corrigir_retorna_405(self):
        resposta = self.client.delete(self.url_corrigir(self.bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_post_em_resumo_retorna_405(self):
        resposta = self.client.post("/api/bugs/resumo/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
