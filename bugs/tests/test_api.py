
from rest_framework.test import APITestCase
from rest_framework import status

from bugs.models import Bug


class BugAPITests(APITestCase):

    def setUp(self):
        self.bug = Bug.objects.create(
            titulo="Erro no login",
            descricao="O sistema não permite entrar.",
            sistema="Sistema Web",
            tempo_estimado=30,
        )

    def test_listar_bugs(self):
        response = self.client.get("/api/bugs/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_cadastrar_bug(self):
        dados = {
            "titulo": "Erro no cadastro",
            "descricao": "O cadastro não funciona.",
            "sistema": "Aplicativo",
        }
        response = self.client.post("/api/bugs/", dados, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["tempo_estimado"], 0)

    def test_filtrar_por_sistema(self):
        response = self.client.get("/api/bugs/?sistema=Web")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_corrigir_bug(self):
        response = self.client.post(
            f"/api/bugs/{self.bug.id}/corrigir/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.bug.refresh_from_db()
        self.assertEqual(self.bug.status, Bug.Status.CORRIGIDO)

    def test_nao_corrigir_bug_fechado(self):
        self.bug.status = Bug.Status.FECHADO
        self.bug.save()

        response = self.client.post(
            f"/api/bugs/{self.bug.id}/corrigir/"
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
