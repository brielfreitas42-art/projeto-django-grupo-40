from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import TestCase

from bugs.models import Bug, Comentario, Desenvolvedor, Projeto


class RelacionamentosTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.projeto = Projeto.objects.create(nome="Loja")
        cls.bug = Bug.objects.create(
            titulo="Erro no login", descricao="Falha ao entrar",
            sistema="Site", projeto=cls.projeto,
        )
        cls.autor = Desenvolvedor.objects.create(nome="Ana", email="ana@example.com")

    def test_bug_com_mais_de_um_desenvolvedor(self):
        outro = Desenvolvedor.objects.create(nome="Leo", email="leo@example.com")
        self.bug.desenvolvedores.add(self.autor, outro)
        self.assertEqual(self.bug.desenvolvedores.count(), 2)
        self.assertEqual(self.autor.bugs.get(), self.bug)
        self.assertEqual(self.projeto.bugs.get(), self.bug)

    def test_protege_projeto_em_uso(self):
        with self.assertRaises(ProtectedError):
            self.projeto.delete()

    def test_comentario_preserva_autor_e_acompanha_exclusao_do_bug(self):
        comentario = self.bug.comentarios.create(autor=self.autor, texto="Corrigido")
        with self.assertRaises(ProtectedError):
            self.autor.delete()
        self.bug.delete()
        self.assertFalse(Comentario.objects.filter(pk=comentario.pk).exists())
        self.assertTrue(Desenvolvedor.objects.filter(pk=self.autor.pk).exists())

    def test_rejeita_comentario_em_branco(self):
        comentario = Comentario(bug=self.bug, autor=self.autor, texto="   ")
        with self.assertRaises(ValidationError) as erro:
            comentario.full_clean()
        self.assertIn("texto", erro.exception.message_dict)

    def test_rejeita_nome_de_projeto_e_email_repetidos(self):
        with self.assertRaises(ValidationError):
            Projeto(nome="Loja").full_clean()
        with self.assertRaises(ValidationError):
            Desenvolvedor(nome="Outra pessoa", email=self.autor.email).full_clean()
