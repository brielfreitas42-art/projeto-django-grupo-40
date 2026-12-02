from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from bugs.models import Bug


class BugAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_superuser(
            username="modelagem", email="modelagem@example.com", password=None,
        )
        cls.bug = Bug.objects.create(
            titulo="Erro ao salvar pedido", descricao="Falha na confirmação.",
            sistema="Loja virtual",
        )
        Bug.objects.create(
            titulo="Erro ao gerar relatório", descricao="Falha ao gerar PDF.",
            sistema="ERP", status="fechado", severidade="alta",
        )

    def formulario(self, **campos):
        request = RequestFactory().get("/admin/bugs/bug/add/")
        request.user = self.usuario
        form_class = admin.site._registry[Bug].get_form(request)
        dados = {
            "titulo": "Erro ao abrir pedido", "descricao": "Falha no formulário.",
            "sistema": "Loja virtual", "tempo_estimado": 30,
            "severidade": "media", "status": "novo",
        }
        dados.update(campos)
        return form_class(data=dados)

    def test_modelo_registrado(self):
        self.assertIn(Bug, admin.site._registry)

    def test_formulario_valido(self):
        form = self.formulario()
        self.assertTrue(form.is_valid(), form.errors)
        bug = form.save()
        self.assertEqual(Bug.objects.get(pk=bug.pk).tempo_estimado, 30)

    def test_formulario_rejeita_campos_invalidos(self):
        for campo, valor in (("titulo", "erro"), ("titulo", "     "),
                             ("sistema", ""), ("sistema", "   ")):
            with self.subTest(campo=campo, valor=valor):
                form = self.formulario(**{campo: valor})
                self.assertFalse(form.is_valid())
                self.assertIn(campo, form.errors)

    def test_data_somente_leitura(self):
        self.assertIn("reportado_em", admin.site._registry[Bug].get_readonly_fields(None))
        form = self.formulario(reportado_em="2000-01-01T00:00:00Z")
        self.assertNotIn("reportado_em", form.fields)
        self.assertTrue(form.is_valid(), form.errors)
        antes = timezone.now()
        bug = form.save()
        self.assertGreaterEqual(bug.reportado_em, antes)

    def test_busca_por_sistema(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("admin:bugs_bug_changelist"),
                                   {"q": "Loja virtual"})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(list(resposta.context["cl"].result_list), [self.bug])

    def test_filtros_da_listagem(self):
        self.client.force_login(self.usuario)
        for filtro, valor in (("severidade__exact", "media"),
                              ("status__exact", "novo"),
                              ("sistema__exact", "Loja virtual")):
            with self.subTest(filtro=filtro):
                resposta = self.client.get(reverse("admin:bugs_bug_changelist"),
                                           {filtro: valor})
                self.assertEqual(resposta.status_code, 200)
                self.assertEqual(list(resposta.context["cl"].result_list), [self.bug])
