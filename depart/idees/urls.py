from django.urls import path  # noqa: F401
from . import views

app_name = "idees"

# Parties B à E : les routes, avec les noms donnés dans l'énoncé
urlpatterns = [
    path("", views.liste, name="liste"),
    path("idees/<int:pk>/", views.detail, name="detail"),
    path("idees/nouvelle/", views.proposer, name="proposer"),
    path("idees/<int:pk>/voter/", views.voter, name="voter"),
    path("moderation/", views.moderation, name="moderation"),
    path("idees/<int:pk>/statut/", views.statut, name="statut"),
]
