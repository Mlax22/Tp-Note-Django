from django.db.models import Count
from django.shortcuts import get_object_or_404, render

from .models import Idee
# Parties B à E : les vues

def liste(request):
    idees = (
        Idee.objects.exclude(statut=Idee.Statut.ECARTEE).select_related("auteur")
        .annotate(nb_votes=Count("votes")).order_by("-nb_votes", "-creee_le")
    )
    return render(request, 'idees/liste.html', {'idees': idees})

def detail(request, pk):
    idee = get_object_or_404(Idee.objects.annotate(nb_votes=Count("votes")), pk=pk)
    return render(request, 'idees/detail.html', {'idee': idee})