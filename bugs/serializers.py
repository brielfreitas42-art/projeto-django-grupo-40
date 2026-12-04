
from rest_framework import serializers
from .models import Bug


class BugSerializer(serializers.ModelSerializer):
    titulo = serializers.CharField(
        min_length=5,
        max_length=200,
        trim_whitespace=True
    )

    descricao = serializers.CharField(
        allow_blank=False,
        trim_whitespace=True
    )

    sistema = serializers.CharField(
        max_length=100,
        allow_blank=False,
        trim_whitespace=True
    )

    tempo_estimado = serializers.IntegerField(
        min_value=0,
        required=False,
        default=0
    )

    class Meta:
        model = Bug
        fields = [
            "id",
            "titulo",
            "descricao",
            "sistema",
            "tempo_estimado",
            "severidade",
            "status",
            "reportado_em",
        ]
        read_only_fields = ["id", "reportado_em"]
