from django.contrib import admin

from .models import Bug


@admin.register(Bug)
class BugAdmin(admin.ModelAdmin):
    list_display = (
        "id", "titulo", "sistema", "severidade", "status",
        "tempo_estimado", "reportado_em",
    )
    list_filter = ("severidade", "status", "sistema")
    search_fields = ("titulo", "descricao", "sistema")
    readonly_fields = ("reportado_em",)
