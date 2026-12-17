from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from bugs.models import Bug, Comentario, Desenvolvedor, Projeto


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

    def test_busca_dos_novos_cadastros(self):
        self.client.force_login(self.usuario)
        projeto = Projeto.objects.create(nome="Loja")
        autor = Desenvolvedor.objects.create(nome="Ana", email="ana@example.com")
        comentario = Comentario.objects.create(
            bug=self.bug, autor=autor, texto="Pedido duplicado",
        )
        for objeto, termo in ((projeto, "Loja"), (autor, "ana@"), (comentario, "Ana")):
            with self.subTest(objeto=objeto):
                url = reverse(f"admin:bugs_{objeto._meta.model_name}_changelist")
                resposta = self.client.get(url, {"q": termo})
                self.assertEqual(list(resposta.context["cl"].result_list), [objeto])
                resposta = self.client.get(url, {"q": "inexistente"})
                self.assertEqual(resposta.context["cl"].result_count, 0)
