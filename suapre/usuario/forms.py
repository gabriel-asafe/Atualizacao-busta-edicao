import random
import string

from django import forms
from django.contrib.auth.models import Group
from django.db import transaction
from django.utils import timezone

from suapre.tesouraria.models import FundoMunicipal

from .models import Agente
from .models import User


class AgenteForm(forms.ModelForm):
    fundo = forms.ModelChoiceField(
        queryset=FundoMunicipal.objects.all(),
        required=False,
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )
    grupo = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        label="Grupo do usuário",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente")
        super().__init__(*args, **kwargs)

    class Meta:
        model = Agente
        fields = ["nome", "cpf", "data_nascimento", "fundo"]
        widgets = {
            "nome": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "cpf": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "data_nascimento": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
        }

    def generate_username(self, cliente_nome: str) -> str:
        base = cliente_nome[:3].lower()
        rand_suffix = "".join(random.choices(string.digits, k=3))  # noqa: S311
        timestamp = timezone.now().strftime("%H%M%S")
        return f"{base}{rand_suffix}{timestamp}"

    @transaction.atomic
    def save(self, commit=True):  # noqa: FBT002
        agente = super().save(commit=False)

        username = self.generate_username(self.cliente.nome)
        senha = self.cleaned_data["cpf"]
        grupo = self.cleaned_data["grupo"]

        user = User.objects.create_user(
            username=username,
            password=senha,
            first_name=agente.nome,
        )
        user.groups.add(grupo)

        agente.usuario = user
        agente.cliente = self.cliente

        if commit:
            agente.save()

        return agente
