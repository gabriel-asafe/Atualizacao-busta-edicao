from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction

from suapre.financeiro.models import FundoMunicipal
from suapre.usuario.constants import MIN_PASSWORD_LENGTH

from .models import UsuarioCliente

User = get_user_model()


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
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
        label="Senha",
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
        label="Confirmar Senha",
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
            "nome",
            "cpf",
            "data_nascimento",
            "fundo",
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

    def clean_password(self):
        value = self.cleaned_data.get("password")
        if value and len(value) < MIN_PASSWORD_LENGTH:
            msg = (
                f"A senha deve ter pelo menos {MIN_PASSWORD_LENGTH} caracteres"
            )
            raise forms.ValidationError(msg)
        return value

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            msg = "As senhas não coincidem"
            raise forms.ValidationError(msg)

        return cleaned_data

    @transaction.atomic
    def save(self, commit=True):
        usuario_cliente = super().save(commit=False)

        username = self.cleaned_data["username"]
        senha = self.cleaned_data["password"]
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
