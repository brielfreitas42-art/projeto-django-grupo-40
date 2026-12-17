from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models


class Projeto(models.Model):
    nome = models.CharField(
        max_length=100, unique=True,
        validators=[RegexValidator(r"\S", "Informe o nome do projeto.")],
    )
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Desenvolvedor(models.Model):
    nome = models.CharField(
        max_length=100,
        validators=[RegexValidator(r"\S", "Informe o nome do desenvolvedor.")],
    )
    email = models.EmailField(unique=True)
    ativo = models.BooleanField(default=True)
    cadastrado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome", "id"]
        verbose_name_plural = "desenvolvedores"

    def __str__(self):
        return f"{self.nome} ({self.email})"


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
    descricao = models.TextField(
        validators=[RegexValidator(r"\S", "Informe a descrição do bug.")],
    )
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
    projeto = models.ForeignKey(
        Projeto, on_delete=models.PROTECT, related_name="bugs",
        null=True, blank=True,
    )
    desenvolvedores = models.ManyToManyField(
        Desenvolvedor, related_name="bugs", blank=True,
    )
    reportado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reportado_em", "-id"]

    def clean_fields(self, exclude=None):
        exclude = set(exclude or ())
        if "titulo" not in exclude and isinstance(self.titulo, str):
            self.titulo = self.titulo.strip()
        if "tempo_estimado" not in exclude and isinstance(
            self.tempo_estimado, (float, Decimal),
        ):
            # IntegerField converte frações para inteiro antes dos validators.
            minutos = Decimal(str(self.tempo_estimado))
            if not minutos.is_finite() or minutos != minutos.to_integral_value():
                raise ValidationError({
                    "tempo_estimado": "Informe uma quantidade inteira de minutos.",
                })
        super().clean_fields(exclude=exclude)

    def __str__(self):
        return self.titulo


class Comentario(models.Model):
    bug = models.ForeignKey(Bug, on_delete=models.CASCADE, related_name="comentarios")
    autor = models.ForeignKey(
        Desenvolvedor, on_delete=models.PROTECT, related_name="comentarios",
    )
    texto = models.TextField(
        validators=[RegexValidator(r"\S", "Informe o texto do comentário.")],
    )
    interno = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["criado_em", "id"]
        verbose_name = "comentário"

    def __str__(self):
        return f"{self.autor.nome} no bug #{self.bug_id}"
