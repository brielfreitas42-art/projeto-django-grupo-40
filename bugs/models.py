from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models


class Bug(models.Model):
    class Severidade(models.TextChoices):
        BAIXA = "baixa", "Baixa"
        MEDIA = "media", "Média"
        ALTA = "alta", "Alta"
        CRITICA = "critica", "Crítica"

    class Status(models.TextChoices):
        NOVO = "novo", "Novo"
        CORRIGINDO = "corrigindo", "Corrigindo"
        CORRIGIDO = "corrigido", "Corrigido"
        FECHADO = "fechado", "Fechado"

    titulo = models.CharField(
        max_length=200,
        validators=[
            MinLengthValidator(5),
            RegexValidator(r"\S", "O título não pode conter apenas espaços."),
        ],
    )
    descricao = models.TextField()
    sistema = models.CharField(
        max_length=100,
        validators=[RegexValidator(r"\S", "Informe o sistema afetado.")],
    )
    tempo_estimado = models.PositiveIntegerField(
        default=0,
        help_text="Estimativa em minutos; 0 indica que ainda não foi informada.",
    )
    severidade = models.CharField(
        max_length=7, choices=Severidade.choices, default=Severidade.MEDIA,
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.NOVO,
    )
    reportado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reportado_em", "-id"]

    def __str__(self):
        return self.titulo
