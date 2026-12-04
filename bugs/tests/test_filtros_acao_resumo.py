from rest_framework import status

from bugs.models import Bug
from bugs.tests.base import BaseAPITestCase


class FiltrosBugTests(BaseAPITestCase):
    def setUp(self):
        self.b1 = self.criar_bug(titulo="Bug um", sistema="Portal Web", severidade="baixa", status="novo")
        self.b2 = self.criar_bug(titulo="Bug dois", sistema="Aplicativo", severidade="alta", status="corrigindo")
        self.b3 = self.criar_bug(titulo="Bug tres", sistema="Aplicativo", severidade="critica", status="fechado")

    def ids(self, query):
        resposta = self.client.get(f"{self.url_lista}?{query}")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        return {item["id"] for item in self.itens(resposta)}

    def test_filtro_por_severidade(self):
        self.assertEqual(self.ids("severidade=alta"), {self.b2.id})

    def test_filtro_por_status(self):
        self.assertEqual(self.ids("status=fechado"), {self.b3.id})

    def test_filtro_por_sistema(self):
        self.assertEqual(self.ids("sistema=Aplicativo"), {self.b2.id, self.b3.id})

    def test_filtro_por_sistema_ignora_maiusculas(self):
        self.assertEqual(self.ids("sistema=aplicativo"), {self.b2.id, self.b3.id})

    def test_filtros_combinados(self):
        self.assertEqual(self.ids("sistema=Aplicativo&status=corrigindo"), {self.b2.id})
        self.assertEqual(self.ids("sistema=Portal&severidade=critica"), set())

    def test_filtro_sem_resultado_retorna_lista_vazia(self):
        self.assertEqual(self.ids("sistema=NaoExiste"), set())

    def test_sem_filtro_retorna_todos(self):
        self.assertEqual(self.ids(""), {self.b1.id, self.b2.id, self.b3.id})


class AcaoCorrigirTests(BaseAPITestCase):
    def test_corrigir_bug_novo_muda_para_corrigido(self):
        bug = self.criar_bug(status="novo")
        resposta = self.client.post(self.url_corrigir(bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["status"], "corrigido")
        bug.refresh_from_db()
        self.assertEqual(bug.status, Bug.Status.CORRIGIDO)

    def test_corrigir_bug_corrigindo_muda_para_corrigido(self):
        bug = self.criar_bug(status="corrigindo")
        resposta = self.client.post(self.url_corrigir(bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_corrigir_bug_fechado_retorna_409_com_mensagem(self):
        bug = self.criar_bug(status="fechado")
        resposta = self.client.post(self.url_corrigir(bug.pk))
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(resposta.data)  # corpo com mensagem clara
        bug.refresh_from_db()
        self.assertEqual(bug.status, Bug.Status.FECHADO)  # não mudou

    def test_corrigir_so_altera_o_status(self):
        bug = self.criar_bug(titulo="Titulo original", severidade="alta")
        self.client.post(self.url_corrigir(bug.pk))
        bug.refresh_from_db()
        self.assertEqual(bug.titulo, "Titulo original")
        self.assertEqual(bug.severidade, Bug.Severidade.ALTA)


class ResumoTests(BaseAPITestCase):
    url = "/api/bugs/resumo/"

    def test_resumo_retorna_200_sem_bugs(self):
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_resumo_com_bugs_retorna_200_e_json(self):
        self.criar_bug(severidade="alta", status="novo")
        self.criar_bug(severidade="baixa", status="corrigido")
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta["Content-Type"], "application/json")
        self.assertTrue(resposta.data)

    def test_resumo_nao_e_confundido_com_id(self):
        # "resumo" não pode cair na rota de detalhe (que daria 404)
        resposta = self.client.get(self.url)
        self.assertNotEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
