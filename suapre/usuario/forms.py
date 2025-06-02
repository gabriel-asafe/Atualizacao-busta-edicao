from django import forms
from django.contrib.auth.models import Group
from django.contrib.auth.models import User
from django.db import transaction

from suapre.financeiro.models import FundoMunicipal

from .models import UsuarioCliente


class UsuarioClienteForm(forms.ModelForm):
    username = forms.Field(
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
        label="Usuário",
    )
    fundo = forms.ModelChoiceField(
        queryset=FundoMunicipal.objects.none(),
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
        if self.cliente.tipo == "consorcio":
            del self.fields["fundo"]
        else:
            self.fields["fundo"].queryset = FundoMunicipal.objects.filter(
                cliente=self.cliente,
            )

    class Meta:
        model = UsuarioCliente
        fields = [
            "username",
            "nome",
            "cpf",
            "data_nascimento",
            "fundo",
            "grupo",
        ]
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

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(
            username=username,
        ).exists():
            error = "Usuário já está em uso"
            raise forms.ValidationError(error)
        return username

    @transaction.atomic
    def save(self, commit=True):
        usuario_cliente = super().save(commit=False)

        username = self.cleaned_data["username"]
        senha = self.cleaned_data["cpf"]
        grupo = self.cleaned_data["grupo"]

        parts = usuario_cliente.nome.strip().split()
        tamanho_nome = 2
        if len(parts) >= tamanho_nome:
            first_name, *_, last_name = parts
        else:
            first_name = parts[0]
            last_name = ""

        user = User.objects.create_user(
            username=username,
            password=senha,
            first_name=first_name,
            last_name=last_name,
        )
        user.groups.add(grupo)

        usuario_cliente.usuario = user
        usuario_cliente.cliente = self.cliente

        if commit:
            usuario_cliente.save()

        return usuario_cliente
