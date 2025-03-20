from django.contrib import admin

from .models import Agente
from .models import User

admin.site.register(User)
admin.site.register(Agente)
