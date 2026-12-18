
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BugResumoView,
    BugViewSet,
    ProjetoViewSet,
    DesenvolvedorViewSet,
    ComentarioViewSet,
)

router = DefaultRouter()

router.register("bugs", BugViewSet, basename="bug")
router.register("projetos", ProjetoViewSet, basename="projeto")
router.register("desenvolvedores", DesenvolvedorViewSet, basename="desenvolvedor")
router.register("comentarios", ComentarioViewSet, basename="comentario")

urlpatterns = [
    path("bugs/resumo/", BugResumoView.as_view(), name="bug-resumo"),
    path("", include(router.urls)),
]
