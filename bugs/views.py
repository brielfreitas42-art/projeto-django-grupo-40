from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Bug
from .serializers import BugSerializer


class BugListCreateView(generics.ListCreateAPIView):
    serializer_class = BugSerializer

    def get_queryset(self):
        queryset = Bug.objects.all()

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


class BugCorrigirView(APIView):
    def post(self, request, pk):
        bug = get_object_or_404(Bug, pk=pk)

        if bug.status == Bug.Status.FECHADO:
            return Response(
                {"erro": "Não é possível corrigir um bug fechado."},
                status=status.HTTP_409_CONFLICT,
            )

        bug.status = Bug.Status.CORRIGIDO
        bug.save(update_fields=["status"])

        return Response(BugSerializer(bug).data)