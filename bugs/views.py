
from django.db.models import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Bug, Projeto, Desenvolvedor, Comentario
from .serializers import (
    BugSerializer,
    ProjetoSerializer,
    DesenvolvedorSerializer,
    ComentarioSerializer,
)


class ProjetoViewSet(viewsets.ModelViewSet):
    queryset = Projeto.objects.all()
    serializer_class = ProjetoSerializer

    def destroy(self, request, *args, **kwargs):
        projeto = self.get_object()
        try:
            projeto.delete()
        except ProtectedError:
            return Response(
                {"erro": "Não é possível excluir um projeto que possui bugs vinculados."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class DesenvolvedorViewSet(viewsets.ModelViewSet):
    queryset = Desenvolvedor.objects.all()
    serializer_class = DesenvolvedorSerializer

    def destroy(self, request, *args, **kwargs):
        desenvolvedor = self.get_object()
        try:
            desenvolvedor.delete()
        except ProtectedError:
            return Response(
                {"erro": "Não é possível excluir um desenvolvedor que possui comentários vinculados."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ComentarioViewSet(viewsets.ModelViewSet):
    queryset = Comentario.objects.select_related("bug", "autor").all()
    serializer_class = ComentarioSerializer


class BugViewSet(viewsets.ModelViewSet):
    serializer_class = BugSerializer
    queryset = Bug.objects.all()

    def get_queryset(self):
        queryset = super().get_queryset()

        severidade = self.request.query_params.get("severidade")
        situacao = self.request.query_params.get("status")
        sistema = self.request.query_params.get("sistema")
        projeto = self.request.query_params.get("projeto")
        desenvolvedor = self.request.query_params.get("desenvolvedor")

        if severidade:
            queryset = queryset.filter(severidade=severidade)

        if situacao:
            queryset = queryset.filter(status=situacao)

        if sistema:
            queryset = queryset.filter(sistema__icontains=sistema)

        if projeto:
            queryset = queryset.filter(projeto_id=projeto)

        if desenvolvedor:
            queryset = queryset.filter(desenvolvedores__id=desenvolvedor)

        return queryset.distinct()

    @action(detail=True, methods=["post"])
    def corrigir(self, request, pk=None):
        bug = self.get_object()

        if bug.status == Bug.Status.FECHADO:
            return Response(
                {"erro": "Não é possível corrigir um bug fechado."},
                status=status.HTTP_409_CONFLICT,
            )

        bug.status = Bug.Status.CORRIGIDO
        bug.save(update_fields=["status"])

        return Response(BugSerializer(bug).data)


class BugResumoView(APIView):
    def get(self, request):
        total = Bug.objects.count()
        por_status = {}

        for status_value, status_label in Bug.Status.choices:
            por_status[status_value] = Bug.objects.filter(
                status=status_value
            ).count()

        return Response({
            "total": total,
            "por_status": por_status,
        })
