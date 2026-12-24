import logging

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Idee

logger = logging.getLogger("idees")


class IdeeForm(forms.ModelForm):
    class Meta:
        model = Idee
        fields = ["titre", "description"]

    def clean_titre(self):
        titre = self.cleaned_data["titre"].strip()
        if len(titre) < 5:
            raise forms.ValidationError("Le titre doit faire au moins 5 caractères.")
        return titre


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


@login_required
def proposer(request):
    if request.method == "POST":
        form = IdeeForm(request.POST)
        if form.is_valid():
            idee = form.save(commit=False)
            idee.auteur = request.user
            idee.save()
            messages.success(request, "Votre idée a été enregistrée.")
            return redirect("idees:detail", pk=idee.pk)
    else:
        form = IdeeForm()
    return render(request, "idees/formulaire.html", {"form": form})


@login_required
@require_POST
def voter(request, pk):
    try:
        idee = Idee.objects.get(pk=pk)
    except Idee.DoesNotExist as erreur:
        raise Http404("Cette idée n'existe pas.") from erreur

    if idee.auteur == request.user:
        return render(request, "idees/detail.html", {"idee": idee}, status=403)

    if idee.votes.filter(votant=request.user).exists():
        messages.error(request, "Vous avez déjà voté pour cette idée.")
        return redirect("idees:detail", pk=idee.pk)

    idee.votes.create(votant=request.user)
    messages.success(request, "Votre vote a bien été pris en compte.")
    return redirect("idees:detail", pk=idee.pk)


@permission_required("idees.moderer_idee", raise_exception=True)
def moderation(request):
    idees = Idee.objects.filter(statut=Idee.Statut.PROPOSEE).select_related("auteur")
    return render(request, "idees/moderation.html", {"idees": idees})


@permission_required("idees.moderer_idee", raise_exception=True)
@require_POST
def statut(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    nouveau = request.POST.get("statut")

    if nouveau not in (Idee.Statut.RETENUE, Idee.Statut.ECARTEE):
        return HttpResponseBadRequest("Statut invalide.")

    idee.statut = nouveau
    idee.save()
    logger.info(
        "%s a passé l'idée %s au statut %s", request.user.username, idee.pk, nouveau
    )
    return redirect("idees:moderation")
