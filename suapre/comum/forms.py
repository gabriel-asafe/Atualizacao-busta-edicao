from django import forms
from django.core.exceptions import ValidationError

from .models import DocumentoFiscal


class DocumentoFiscalForm(forms.ModelForm):
    arquivo = forms.FileField(
        label="Arquivo",
        required=True,
        widget=forms.FileInput(
            attrs={
                "class": (
                    "block w-full text-gray-700 px-3 py-2 border "
                    "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent sm:text-sm"
                ),
            },
        ),
    )

    class Meta:
        model = DocumentoFiscal
        fields = ["tipo", "numero", "chave", "valor"]
        localized_fields = ("valor",)
        widgets = {
            "tipo": forms.Select(
                choices=DocumentoFiscal.Tipo.choices,
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "numero": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "chave": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "valor": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm border-gray-300 "
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente

    def clean_numero(self):
        value = str(self.cleaned_data.get("numero"))
        if not value.isdecimal():
            error = (
                "Número do Documento Fiscal precisa ser um número inteiro "
                "valido"
            )
            raise ValidationError(error)
        return value
