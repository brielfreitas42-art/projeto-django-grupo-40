from django.urls import path
from .views import BugListCreateView, BugCorrigirView

urlpatterns = [
    path("bugs/", BugListCreateView.as_view(), name="bug-list-create"),
    path(
        "bugs/<int:pk>/corrigir/",
        BugCorrigirView.as_view(),
        name="bug-corrigir",
    ),
]