from rest_framework import status

from bugs.models import Bug, Projeto, Desenvolvedor, Comentario
from bugs.tests.base import BaseAPITestCase


class APIRelacionamentosTests(BaseAPITestCase):

    def test_criar_e_listar_projeto(self):
        resposta = self.client.post(
            "/api/projetos/",
            {"nome": "Loja", "descricao": "Projeto da loja", "ativo": True},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

        lista = self.client.get("/api/projetos/")
        self.assertEqual(lista.status_code, status.HTTP_200_OK)

    def test_criar_e_listar_desenvolvedor(self):
        resposta = self.client.post(
            "/api/desenvolvedores/",
            {"nome": "Ana", "email": "ana@example.com", "ativo": True},
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

        lista = self.client.get("/api/desenvolvedores/")
        self.assertEqual(lista.status_code, status.HTTP_200_OK)

    def test_criar_comentario(self):
        bug = self.criar_bug()
        autor = Desenvolvedor.objects.create(
            nome="Ana",
            email="ana@example.com",
        )

        resposta = self.client.post(
            "/api/comentarios/",
            {
                "bug": bug.id,
                "autor": autor.id,
                "texto": "Problema identificado",
                "interno": False,
            },
            format="json",
        )

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comentario.objects.count(), 1)

    def test_bug_com_projeto_e_desenvolvedor(self):
        projeto = Projeto.objects.create(nome="Sistema Loja")
        desenvolvedor = Desenvolvedor.objects.create(
            nome="Carlos",
            email="carlos@example.com",
        )

        resposta = self.client.post(
            "/api/bugs/",
            self.payload_valido(
                projeto=projeto.id,
                desenvolvedores=[desenvolvedor.id],
            ),
            format="json",
        )

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

        bug = Bug.objects.get(pk=resposta.data["id"])
        self.assertEqual(bug.projeto, projeto)
        self.assertIn(desenvolvedor, bug.desenvolvedores.all())

    def test_excluir_projeto_em_uso_retorna_409(self):
        projeto = Projeto.objects.create(nome="Projeto protegido")
        self.criar_bug(projeto=projeto)

        resposta = self.client.delete(f"/api/projetos/{projeto.id}/")

        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)

    def test_excluir_desenvolvedor_com_comentario_retorna_409(self):
        bug = self.criar_bug()
        autor = Desenvolvedor.objects.create(
            nome="Marcos",
            email="marcos@example.com",
        )
        Comentario.objects.create(
            bug=bug,
            autor=autor,
            texto="Comentário de teste",
        )

        resposta = self.client.delete(
            f"/api/desenvolvedores/{autor.id}/"
        )

        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)

    def test_filtrar_bugs_por_projeto(self):
        projeto1 = Projeto.objects.create(nome="Projeto A")
        projeto2 = Projeto.objects.create(nome="Projeto B")
        bug1 = self.criar_bug(titulo="Bug do projeto A", projeto=projeto1)
        self.criar_bug(titulo="Bug do projeto B", projeto=projeto2)

        resposta = self.client.get(f"/api/bugs/?projeto={projeto1.id}")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        itens = self.itens(resposta)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["id"], bug1.id)

    def test_filtrar_bugs_por_desenvolvedor(self):
        dev1 = Desenvolvedor.objects.create(nome="Dev 1", email="dev1@example.com")
        dev2 = Desenvolvedor.objects.create(nome="Dev 2", email="dev2@example.com")
        bug1 = self.criar_bug(titulo="Bug do dev 1")
        bug1.desenvolvedores.add(dev1)
        bug2 = self.criar_bug(titulo="Bug do dev 2")
        bug2.desenvolvedores.add(dev2)

        resposta = self.client.get(f"/api/bugs/?desenvolvedor={dev1.id}")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        itens = self.itens(resposta)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["id"], bug1.id)

    def test_excluir_bug_remove_comentarios_em_cascata(self):
        bug = self.criar_bug()
        autor = Desenvolvedor.objects.create(nome="Autor", email="autor@example.com")
        Comentario.objects.create(bug=bug, autor=autor, texto="Comentario teste")

        resposta = self.client.delete(f"/api/bugs/{bug.id}/")

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Comentario.objects.count(), 0)