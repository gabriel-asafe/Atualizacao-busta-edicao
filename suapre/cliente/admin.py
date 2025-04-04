from django.contrib import admin

from .models import Cliente
from .models import ClienteModulo
from .models import Modulo

# Register your models here.
admin.site.register(Cliente)
admin.site.register(Modulo)
admin.site.register(ClienteModulo)
