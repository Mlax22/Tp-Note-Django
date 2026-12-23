from django.contrib import admin  # noqa: F401
from .models import Idee, Vote
# Partie A : l'administration des idées

admin.site.register(Idee)
admin.site.register(Vote)