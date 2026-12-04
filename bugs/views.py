
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Bug
from .serializers import BugSerializer


class BugViewSet(viewsets.ModelViewSet):
    serializer_class = BugSerializer
    queryset = Bug.objects.all()

    def get_queryset(self):
        queryset = super().get_queryset()

        severidade = self.request.query_params.get("severidade")
        situacao = self.request.query_params.get("status")
        sistema = self.request.query_params.get("sistema")

        if severidade:
            queryset = queryset.filter(severidade=severidade)

        if situacao:
            queryset = queryset.filter(status=situacao)

        if sistema:
            queryset = queryset.filter(sistema__icontains=sistema)

        return queryset

    @action(detail=True, methods=["post"])
    def corrigir(self, request, pk=None):
        bug = self.get_object()

        if bug.status == Bug.Status.FECHADO:
            return Response(
                {"erro": "Nao e possivel corrigir um bug fechado."},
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
