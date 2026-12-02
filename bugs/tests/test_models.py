from decimal import Decimal

from django.apps import apps
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from bugs.models import Bug


class BugModelTests(TestCase):
    def novo_bug(self, **campos):
        dados = {
            "titulo": "Erro ao salvar pedido",
            "descricao": "O pedido não é salvo ao confirmar o formulário.",
            "sistema": "Loja virtual",
        }
        dados.update(campos)
        return Bug(**dados)

    def test_modelo_bug_registrado(self):
        self.assertIn("bug", apps.get_app_config("bugs").models)

    def test_criacao_e_defaults(self):
        bug = self.novo_bug()
        bug.full_clean()
        bug.save()
        bug.refresh_from_db()
        self.assertEqual(bug.titulo, "Erro ao salvar pedido")
        self.assertEqual(bug.sistema, "Loja virtual")
        self.assertEqual(bug.tempo_estimado, 0)
        self.assertEqual(bug.severidade, "media")
        self.assertEqual(bug.status, "novo")
        self.assertEqual(str(bug), "Erro ao salvar pedido")

    def test_titulo_invalido(self):
        for titulo in ("", "erro", "     ", "a    ", "  erro  "):
            with self.subTest(titulo=titulo):
                with self.assertRaises(ValidationError) as erro:
                    self.novo_bug(titulo=titulo).full_clean()
                self.assertIn("titulo", erro.exception.message_dict)

    def test_titulo_com_cinco_caracteres(self):
        self.novo_bug(titulo="Falha").full_clean()

    def test_titulo_sem_espacos_externos(self):
        bug = self.novo_bug(titulo="  Erro no pedido  ")
        bug.full_clean()
        self.assertEqual(bug.titulo, "Erro no pedido")

    def test_sistema_invalido(self):
        for sistema in ("", "   ", "\t\n"):
            with self.subTest(sistema=sistema):
                with self.assertRaises(ValidationError) as erro:
                    self.novo_bug(sistema=sistema).full_clean()
                self.assertIn("sistema", erro.exception.message_dict)

    def test_descricao_obrigatoria(self):
        for descricao in ("", "   ", "\t\n"):
            with self.subTest(descricao=descricao):
                with self.assertRaises(ValidationError) as erro:
                    self.novo_bug(descricao=descricao).full_clean()
                self.assertIn("descricao", erro.exception.message_dict)

    def test_estimativa(self):
        for minutos in (0, 120, 0.0, Decimal("120.0")):
            self.novo_bug(tempo_estimado=minutos).full_clean()
        with self.assertRaises(ValidationError) as erro:
            self.novo_bug(tempo_estimado=-1).full_clean()
        self.assertIn("tempo_estimado", erro.exception.message_dict)

    def test_estimativa_nao_trunca_fracoes(self):
        for minutos in (-0.5, 5.9, Decimal("-0.5"), Decimal("5.9"),
                        float("nan"), float("inf")):
            with self.subTest(minutos=minutos):
                with self.assertRaises(ValidationError) as erro:
                    self.novo_bug(tempo_estimado=minutos).full_clean()
                self.assertIn("tempo_estimado", erro.exception.message_dict)

    def test_validacao_respeita_campos_excluidos(self):
        self.novo_bug(titulo="a", tempo_estimado=5.9).full_clean(
            exclude=["titulo", "tempo_estimado"],
        )

    def test_choices(self):
        for severidade in ("baixa", "media", "alta", "critica"):
            self.novo_bug(severidade=severidade).full_clean()
        for status in ("novo", "corrigindo", "corrigido", "fechado"):
            self.novo_bug(status=status).full_clean()
        for campo, valor in (("severidade", "urgente"), ("status", "resolvido")):
            with self.subTest(campo=campo):
                with self.assertRaises(ValidationError) as erro:
                    self.novo_bug(**{campo: valor}).full_clean()
                self.assertIn(campo, erro.exception.message_dict)

    def test_data_automatica(self):
        antes = timezone.now()
        bug = self.novo_bug()
        bug.save()
        self.assertLessEqual(antes, bug.reportado_em)
        self.assertLessEqual(bug.reportado_em, timezone.now())
        self.assertTrue(timezone.is_aware(bug.reportado_em))
        data_original = bug.reportado_em
        bug.descricao = "Descrição atualizada após a investigação."
        bug.save()
        bug.refresh_from_db()
        self.assertEqual(bug.reportado_em, data_original)

    def test_ordenacao(self):
        primeiro = self.novo_bug()
        primeiro.save()
        segundo = self.novo_bug(titulo="Erro ao abrir pedido")
        segundo.save()
        Bug.objects.update(reportado_em=timezone.now())
        self.assertEqual(list(Bug.objects.values_list("id", flat=True)),
                         [segundo.id, primeiro.id])
