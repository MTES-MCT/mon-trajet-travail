"""Adresses des pages du service."""

from django.urls import path

from accueil.views import accueil
from bilan.views import mes_alternatives, methode, mon_bilan
from formulaire.views import mes_horaires, mon_trajet, suggestions_adresses

urlpatterns = [
    path("", accueil, name="accueil"),
    path("mon-trajet/", mon_trajet, name="mon_trajet"),
    path("suggestions-adresses/", suggestions_adresses, name="suggestions_adresses"),
    path("mes-horaires/", mes_horaires, name="mes_horaires"),
    path("mon-bilan/", mon_bilan, name="mon_bilan"),
    path("mes-alternatives/", mes_alternatives, name="mes_alternatives"),
    path("methode-et-sources/", methode, name="methode"),
]
