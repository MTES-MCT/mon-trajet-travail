"""Adresses des pages du service."""

from django.urls import path

from accueil.views import accueil
from formulaire.views import mes_collegues, mes_horaires, mon_bilan, mon_trajet

urlpatterns = [
    path("", accueil, name="accueil"),
    path("mon-trajet/", mon_trajet, name="mon_trajet"),
    path("mes-horaires/", mes_horaires, name="mes_horaires"),
    path("mes-collegues/", mes_collegues, name="mes_collegues"),
    path("mon-bilan/", mon_bilan, name="mon_bilan"),
]
