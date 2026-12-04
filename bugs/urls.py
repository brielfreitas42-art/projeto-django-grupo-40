
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BugResumoView, BugViewSet

router = DefaultRouter()
router.register("bugs", BugViewSet, basename="bug")

urlpatterns = [
    path("bugs/resumo/", BugResumoView.as_view(), name="bug-resumo"),
    path("", include(router.urls)),
]
