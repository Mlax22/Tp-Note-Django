from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .models import Idee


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
