from django.contrib import admin
from django.contrib.auth import admin as auth_admin

from suapre.usuario.forms import UserChangeForm
from suapre.usuario.forms import UserCreationForm

from .models import User
from .models import UsuarioCliente

admin.site.register(UsuarioCliente)


@admin.register(User)
class UserAdmin(auth_admin.UserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    fieldsets = (
        ("User", {"fields": ("name",)}),
        *auth_admin.UserAdmin.fieldsets,
    )
    list_display = ["username", "name", "is_superuser"]
    search_fields = ["name"]
