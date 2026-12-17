from django.contrib import admin

from .models import Bug, Comentario, Desenvolvedor, Projeto


@admin.register(Bug)
class BugAdmin(admin.ModelAdmin):
    list_display = (
        "id", "titulo", "projeto", "sistema", "severidade", "status",
        "tempo_estimado", "reportado_em",
    )
    list_filter = ("severidade", "status", "sistema", "projeto")
    search_fields = ("titulo", "descricao", "sistema", "projeto__nome")
    readonly_fields = ("reportado_em",)
    list_select_related = ("projeto",)
    autocomplete_fields = ("projeto", "desenvolvedores")


@admin.register(Projeto)
class ProjetoAdmin(admin.ModelAdmin):
    list_display = ("nome", "ativo", "criado_em")
    list_filter = ("ativo", "criado_em")
    search_fields = ("nome", "descricao")


@admin.register(Desenvolvedor)
class DesenvolvedorAdmin(admin.ModelAdmin):
    list_display = ("nome", "email", "ativo", "cadastrado_em")
    list_filter = ("ativo", "cadastrado_em")
    search_fields = ("nome", "email")


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ("bug", "autor", "interno", "criado_em", "atualizado_em")
    list_filter = ("interno", "criado_em")
    search_fields = ("texto", "bug__titulo", "autor__nome")
    autocomplete_fields = ("bug", "autor")
    list_select_related = ("bug", "autor")
