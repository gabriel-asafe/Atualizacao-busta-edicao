from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone

from suapre.comum.models import Funcionario
from suapre.comum.widgets import AutocompleteWidget

from .models import DOCUMENTO_TIPO_CHOICES
from .models import AditivoContrato
from .models import Arquivo
from .models import ContaBancaria
from .models import Contrato
from .models import ContratoAnexo
from .models import Despesa
from .models import DespesaFuncionario
from .models import EmentarioDespesa
from .models import EmentarioDespesaItem
from .models import Empenho
from .models import Exercicio
from .models import FonteReceita
from .models import Fornecedor
from .models import FundoMunicipal
from .models import IndiceMinimoInvestimentoDespesa
from .models import Liquidacao
from .models import Pagamento
from .models import Receita
from .models import RetencaoFonte
from .models import TipoRetencaoFonte
from .models import TransacaoFinanceira


class ExercicioForm(forms.ModelForm):
    class Meta:
        model = Exercicio
        fields = ["ano", "descricao"]

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente

    def clean_ano(self):
        ano = self.cleaned_data.get("ano")
        if Exercicio.objects.filter(
            cliente=self.instance.cliente,
            ano=ano,
        ).exists():
            error = "Já existe um exercício para este ano"
            raise forms.ValidationError(error)
        return ano


class FornecedorForm(forms.ModelForm):
    class Meta:
        model = Fornecedor
        fields = [
            "nome",
            "cnpj",
            "cpf",
            "email",
            "telefone",
            "regime_tributacao",
        ]
        labels = {
            "nome": "Nome",
            "cnpj": "CNPJ",
            "cpf": "CPF",
            "email": "E-mail",
            "telefone": "Telefone",
            "regime_tributacao": "Regime de Tributação",
        }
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
            "cnpj": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm mask-cnpj"
                    ),
                },
            ),
            "cpf": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm mask-cpf"
                    ),
                },
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "telefone": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm mask-celular"
                    ),
                },
            ),
            "regime_tributacao": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente

    def clean_cnpj(self):
        cnpj = self.cleaned_data.get("cnpj")

        if cnpj == "":
            return cnpj

        if Fornecedor.objects.filter(
            cliente=self.instance.cliente,
            cnpj=cnpj,
        ).exists():
            error = "Já existe um fornecedor com este CNPJ"
            raise forms.ValidationError(error)

        return cnpj

    def clean_cpf(self):
        value = self.cleaned_data.get("cpf")

        if value == "":
            return value

        if Fornecedor.objects.filter(
            cliente=self.instance.cliente,
            cnpj=value,
        ).exists():
            error = "Já existe um fornecedor com este CPF"
            raise forms.ValidationError(error)

        return value

    def clean(self):
        cleaned_data = super().clean()
        cpf = cleaned_data.get("cpf")
        cnpj = cleaned_data.get("cnpj")

        if not cpf and not cnpj:
            msg = "Você deve preencher pelo menos um dos campos: CPF ou CNPJ"
            raise ValidationError(
                msg,
            )

        return cleaned_data


class FuncionarioForm(forms.ModelForm):
    class Meta:
        model = Funcionario
        fields = [
            "nome",
            "cpf",
            "matricula",
            "cargo",
            "email",
            "telefone",
            "data_admissao",
            "data_demissao",
            "status",
        ]
        labels = {
            "nome": "Nome",
            "cpf": "CPF",
            "matricula": "Matrícula",
            "cargo": "Cargo",
            "email": "E-mail",
            "telefone": "Telefone",
            "data_admissao": "Data de Admissão",
            "data_demissao": "Data de Demissão",
            "status": "Status",
        }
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
                        "sm:text-sm mask-cpf"
                    ),
                },
            ),
            "matricula": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "cargo": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "telefone": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm mask-celular"
                    ),
                },
            ),
            "data_admissao": forms.DateInput(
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
            "data_demissao": forms.DateInput(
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
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente

    def clean_cpf(self):
        cpf = self.cleaned_data.get("cpf")
        if (
            cpf
            and Funcionario.objects.filter(
                cliente=self.instance.cliente,
                cpf=cpf,
            )
            .exclude(pk=self.instance.pk if self.instance.pk else None)
            .exists()
        ):
            error = "Já existe um funcionário com este CPF"
            raise forms.ValidationError(error)
        return cpf

    def clean_matricula(self):
        matricula = self.cleaned_data.get("matricula")
        if (
            matricula
            and Funcionario.objects.filter(
                cliente=self.instance.cliente,
                matricula=matricula,
            )
            .exclude(pk=self.instance.pk if self.instance.pk else None)
            .exists()
        ):
            error = "Já existe um funcionário com esta matrícula"
            raise forms.ValidationError(error)
        return matricula

    def clean(self):
        cleaned_data = super().clean()
        data_admissao = cleaned_data.get("data_admissao")
        data_demissao = cleaned_data.get("data_demissao")

        if data_admissao and data_demissao and data_demissao < data_admissao:
            self.add_error(
                "data_demissao",
                "A Data de Demissão não pode ser anterior à Data de Admissão.",
            )

        return cleaned_data


class ContaBancariaForm(forms.ModelForm):
    class Meta:
        model = ContaBancaria
        fields = [
            "fundo_municipal",
            "banco",
            "agencia",
            "numero_conta",
            "descricao",
            "saldo_atual",
            "e_receita_vinculada",
        ]
        localized_fields = ("saldo_atual",)
        labels = {
            "fundo_municipal": "Fundo Municipal",
            "agencia": "Agência",
            "numero_conta": "Número da Conta",
            "descricao": "Descrição",
            "saldo_atual": "Saldo Atual",
            "e_receita_vinculada": "É Receita Vinculada",
        }
        widgets = {
            "fundo_municipal": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "banco": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "agencia": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "numero_conta": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "saldo_atual": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm border-gray-300 "
                    ),
                },
            ),
            "e_receita_vinculada": forms.CheckboxInput(
                attrs={
                    "class": (
                        "block w-6 h-6 border-gray-300 rounded focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent"
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente
        if cliente and cliente.tipo == "consorcio":
            del self.fields["fundo_municipal"]
        else:
            self.fields[
                "fundo_municipal"
            ].queryset = FundoMunicipal.objects.filter(cliente=cliente)

    def clean(self):
        cleaned_data = super().clean()
        fundo = cleaned_data.get("fundo_municipal", None)

        if (
            self.instance.cliente
            and self.instance.cliente.tipo == "consorcio"
            and fundo
        ):
            msg = (
                "Contas bancárias de Consórcios não "
                "podem estar vinculadas a Fundos Municipais"
            )
            raise ValidationError(msg)

        return cleaned_data


class FonteReceitaForm(forms.ModelForm):
    class Meta:
        model = FonteReceita
        fields = ["nome", "sigla", "codigo", "descricao"]
        widgets = {
            "nome": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "sigla": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
            "codigo": forms.NumberInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "rows": 3,
                },
            ),
        }


class ContratoForm(forms.ModelForm):
    termo_contrato_assinado = forms.FileField(
        label="Termo de Contrato Assinado",
        required=True,
        widget=forms.FileInput(
            attrs={
                "class": (
                    "block w-full text-gray-700 px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )
    extrato_publicacao_contrato = forms.FileField(
        label="Extrato de Publicação de Contrato",
        required=True,
        widget=forms.FileInput(
            attrs={
                "class": (
                    "block w-full text-gray-700 px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )

    class Meta:
        model = Contrato
        fields = [
            "fornecedor",
            "tipo_licitacao",
            "exercicio",
            "numero_licitatorio",
            "numero_administrativo",
            "descricao",
            "valor_total",
            "total_pago",
            "data_inicio",
            "data_fim",
            "status",
            "e_ata",
        ]
        localized_fields = ("valor_total", "total_pago")
        labels = {
            "tipo_licitacao": "Tipo de Licitação",
            "exercicio": "Exercício",
            "numero_licitatorio": "Número do Processo Licitatório",
            "numero_administrativo": "Número do Processo Administrativo",
            "descricao": "Descrição",
            "valor_total": "Valor Total",
            "total_pago": "Total Pago",
            "data_inicio": "Data de Início",
            "data_fim": "Data de Fim",
            "status": "Status",
            "e_ata": "É ata?",
        }
        widgets = {
            "fornecedor": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "tipo_licitacao": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "exercicio": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "numero_licitatorio": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "numero_administrativo": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "rows": 3,
                },
            ),
            "valor_total": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                    "step": "0.01",
                },
            ),
            "total_pago": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "step": "0.01",
                },
            ),
            "data_inicio": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "data_fim": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "e_ata": forms.CheckboxInput(
                attrs={
                    "class": (
                        "block w-6 h-6 border-gray-300 rounded focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent"
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente")
        super().__init__(*args, **kwargs)
        self.fields["fornecedor"].queryset = Fornecedor.objects.filter(
            cliente=self.cliente,
        )
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=self.cliente,
        )

    def clean_valor_total(self):
        valor_total = self.cleaned_data.get("valor_total")
        if valor_total is not None and valor_total < 0:
            error = "O Valor Total não pode ser negativo"
            raise ValidationError(error)
        return valor_total

    def clean_total_pago(self):
        total_pago = self.cleaned_data.get("total_pago")
        if total_pago is not None and total_pago < 0:
            error = "O Total Pago não pode ser negativo"
            raise ValidationError(error)
        return total_pago

    def clean(self):
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get("data_inicio")
        data_fim = cleaned_data.get("data_fim")

        if data_inicio and data_fim and data_fim < data_inicio:
            self.add_error(
                "data_fim",
                "A Data de Fim não pode ser anterior à Data de Início.",
            )

        return cleaned_data

    def save(self, commit=True):
        with transaction.atomic():
            contrato = super().save(commit=False)
            contrato.cliente = self.cliente

            if not commit:
                return contrato

            contrato.save()

            termo = Arquivo.objects.create(
                cliente=self.cliente,
                arquivo=self.cleaned_data["termo_contrato_assinado"],
                descricao="TERMO DE CONTRATO ASSINADO",
            )
            ContratoAnexo.objects.create(
                cliente=self.cliente,
                contrato=contrato,
                arquivo=termo,
            )

            extrato = Arquivo.objects.create(
                cliente=self.cliente,
                arquivo=self.cleaned_data["extrato_publicacao_contrato"],
                descricao="EXTRATO DE PUBLICAÇÃO DE CONTRATO",
            )
            ContratoAnexo.objects.create(
                cliente=self.cliente,
                contrato=contrato,
                arquivo=extrato,
            )

            return contrato


class ContratoUpdateForm(forms.ModelForm):
    class Meta:
        model = Contrato
        fields = [
            "numero_licitatorio",
            "numero_administrativo",
            "descricao",
            "valor_total",
            "total_pago",
            "data_inicio",
            "data_fim",
            "status",
            "e_ata",
        ]
        localized_fields = ("valor_total", "total_pago")
        labels = {
            "numero_licitatorio": "Número do Processo Licitatório",
            "numero_administrativo": "Número do Processo Administrativo",
            "descricao": "Descrição",
            "valor_total": "Valor Total",
            "total_pago": "Total Pago",
            "data_inicio": "Data de Início",
            "data_fim": "Data de Fim",
            "status": "Status",
            "e_ata": "É ata?",
        }
        widgets = {
            "numero_licitatorio": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "numero_administrativo": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "rows": 3,
                },
            ),
            "valor_total": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
            "total_pago": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
            "data_inicio": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "data_fim": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "e_ata": forms.CheckboxInput(
                attrs={
                    "class": (
                        "block w-6 h-6 border-gray-300 rounded focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent"
                    ),
                },
            ),
        }

    def clean_valor_total(self):
        valor_total = self.cleaned_data.get("valor_total")
        if valor_total is not None and valor_total < 0:
            error = "O Valor Total não pode ser negativo"
            raise ValidationError(error)
        return valor_total

    def clean_total_pago(self):
        total_pago = self.cleaned_data.get("total_pago")
        if total_pago is not None and total_pago < 0:
            error = "O Total Pago não pode ser negativo"
            raise ValidationError(error)
        return total_pago

    def clean(self):
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get("data_inicio")
        data_fim = cleaned_data.get("data_fim")

        if data_inicio and data_fim and data_fim < data_inicio:
            self.add_error(
                "data_fim",
                "A Data de Fim não pode ser anterior à Data de Início.",
            )

        valor_total = cleaned_data.get("valor_total")
        total_pago = cleaned_data.get("total_pago")

        if valor_total and total_pago and valor_total < total_pago:
            self.add_error(
                "total_pago",
                (
                    "O Total Pago não pode ser "
                    "maior que o Valor Total do Contrato"
                ),
            )
        return cleaned_data


class LiquidacaoForm(forms.ModelForm):
    e_investimento = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(
            attrs={
                "class": (
                    "block w-6 h-6 border-gray-300 rounded focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent"
                ),
            },
        ),
    )

    class Meta:
        model = Liquidacao
        fields = [
            "codigo",
            "valor_liquidado",
            "data_liquidacao",
            "exercicio",
            "tomador",
            "e_investimento",
        ]
        localized_fields = ("valor_liquidado",)
        labels = {
            "codigo": "Código",
            "valor_liquidado": "Valor Liquidado",
            "data_liquidacao": "Data da Liquidação",
            "exercicio": "Exercício",
            "tomador": "Tomador",
            "e_investimento": "É Investimento?",
        }
        widgets = {
            "codigo": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
            "valor_liquidado": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
            "data_liquidacao": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "exercicio": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "tomador": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        self.despesa = kwargs.pop("despesa", None)
        self.empenho = kwargs.pop("empenho", None)
        super().__init__(*args, **kwargs)
        self.instance.despesa = self.despesa
        self.instance.empenho = self.empenho
        self.instance.cliente = self.despesa.cliente
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=self.despesa.cliente,
        )
        if self.despesa.cliente.tipo == "consorcio":
            del self.fields["tomador"]
            del self.fields["e_investimento"]
        else:
            self.fields["tomador"].queryset = FundoMunicipal.objects.filter(
                cliente=self.despesa.cliente,
            )

    def clean_data_liquidacao(self):
        data_liquidacao = self.cleaned_data.get("data_liquidacao")

        if not data_liquidacao:
            return data_liquidacao

        if data_liquidacao > timezone.now().date():
            msg = "A data da liquidação não pode ser futura"
            raise forms.ValidationError(msg)

        return data_liquidacao

    def clean_valor_liquidado(self):
        valor_liquidado = self.cleaned_data.get("valor_liquidado")
        if not valor_liquidado:
            msg = "O valor a ser liquidado é obrigatório"
            raise forms.ValidationError(
                msg,
            )

        if valor_liquidado <= 0:
            msg = "O valor a ser liquidado deve ser maior que zero"
            raise forms.ValidationError(
                msg,
            )

        # Calcula o valor já liquidado
        valor_ja_liquidado = (
            Liquidacao.objects.filter(
                empenho=self.empenho,
                cliente=self.despesa.cliente,
            ).aggregate(total=Sum("valor_liquidado"))["total"]
            or 0
        )

        valor_restante = self.empenho.valor_empenhado - valor_ja_liquidado

        if valor_liquidado > valor_restante:
            msg = (
                "O valor a ser liquidado não pode ser maior que o valor "
                f"restante (R$ {valor_restante})"
            )
            raise forms.ValidationError(msg)

        return valor_liquidado

    def clean_codigo(self):
        codigo = self.cleaned_data.get("codigo")
        if not codigo:
            msg = "O código da liquidação é obrigatório"
            raise forms.ValidationError(msg)

        if Liquidacao.objects.filter(
            despesa=self.despesa,
            cliente=self.despesa.cliente,
            codigo=codigo,
        ).exists():
            msg = "Já existe uma liquidação com este código"
            raise forms.ValidationError(msg)

        return codigo

    def clean(self):
        cleaned_data = super().clean()
        cliente = self.despesa.cliente
        tomador = cleaned_data.get("tomador", None)

        if cliente.tipo == "consorcio" and tomador:
            msg = "Consórcios não podem ter Fundo Tomador"
            raise ValidationError(msg)

        return cleaned_data

    def save(self, commit=True):
        liquidacao = super().save(commit=False)
        if commit:
            with transaction.atomic():
                liquidado = (
                    Liquidacao.objects.filter(
                        despesa=self.despesa,
                        cliente=self.despesa.cliente,
                    ).aggregate(total=Sum("valor_liquidado"))["total"]
                    or 0
                )

                total = liquidado + liquidacao.valor_liquidado
                if total >= self.despesa.valor_total:
                    self.despesa.status = Despesa.Status.PROCESSADA
                    self.despesa.save()
                liquidacao.save()
        return liquidacao


class PagamentoForm(forms.ModelForm):
    conta_bancaria = forms.ModelChoiceField(
        queryset=ContaBancaria.objects.none(),
        required=True,
        label="Conta Bancária",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm "
                    "focus:ring-2 focus:ring-blue-500 "
                    "sm:text-sm"
                ),
            },
        ),
    )
    exercicio = forms.ModelChoiceField(
        queryset=Exercicio.objects.none(),
        required=True,
        label="Exercício Financeiro",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm "
                    "focus:ring-2 focus:ring-blue-500 "
                    "sm:text-sm"
                ),
            },
        ),
    )

    class Meta:
        model = Pagamento
        fields = ["data_pagamento", "exercicio"]
        widgets = {
            "data_pagamento": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        self.liquidacao = kwargs.pop("liquidacao", None)
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.liquidacao = self.liquidacao
        self.instance.despesa = self.liquidacao.despesa
        self.instance.cliente = cliente
        self.despesa = self.liquidacao.despesa
        self.fields["conta_bancaria"].queryset = ContaBancaria.objects.filter(
            cliente=cliente,
        )
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=cliente,
        )


class ReceitaForm(forms.ModelForm):
    conta_bancaria = forms.ModelChoiceField(
        queryset=ContaBancaria.objects.none(),
        required=True,
        label="Conta Bancária",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm "
                    "focus:ring-2 focus:ring-blue-500 "
                    "sm:text-sm"
                ),
            },
        ),
    )
    fonte = forms.ModelChoiceField(
        queryset=FonteReceita.objects.none(),
        empty_label="Selecione uma fonte",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
        required=True,
        label="Fonte de Receita",
    )

    class Meta:
        model = Receita
        fields = [
            "fonte",
            "descricao",
            "valor",
            "data_recebimento",
            "exercicio",
        ]
        localized_fields = ("valor",)
        widgets = {
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                    "rows": 3,
                },
            ),
            "valor": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                    "step": "0.01",
                },
            ),
            "data_recebimento": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
            "exercicio": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        self.cliente = cliente
        super().__init__(*args, **kwargs)
        self.fields["conta_bancaria"].queryset = ContaBancaria.objects.filter(
            cliente=cliente,
        )
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=cliente,
        )
        # Se tiver, tentar popular as fontes com base na conta
        if self.data.get("conta_bancaria"):
            try:
                conta_id = self.data.get("conta_bancaria")
                conta = get_object_or_404(
                    ContaBancaria,
                    cliente=cliente,
                    pk=conta_id,
                )
                self.fields["fonte"].queryset = FonteReceita.objects.filter(
                    cliente=cliente,
                    relacoes_contas_bancarias__conta_bancaria=conta,
                )
            except (ValueError, TypeError):
                self.fields["fonte"].queryset = FonteReceita.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        valor = cleaned_data.get("valor")
        data_recebimento = cleaned_data.get("data_recebimento")

        if valor and valor <= 0:
            self.add_error(
                "valor",
                "O valor deve ser maior que zero",
            )

        if data_recebimento and data_recebimento > timezone.now().date():
            self.add_error(
                "data_recebimento",
                "A data de recebimento não pode ser futura",
            )

        return cleaned_data

    def save(self, commit=True):
        receita = super().save(commit=False)
        receita.cliente = self.cliente
        conta_bancaria = self.cleaned_data["conta_bancaria"]
        valor = self.cleaned_data["valor"]

        with transaction.atomic():
            t = TransacaoFinanceira.objects.create(
                cliente=self.cliente,
                exercicio=receita.exercicio,
                conta_bancaria=conta_bancaria,
                tipo="entrada",
                descricao=f"Entrada de receita da fonte {receita.fonte.nome}",
                valor=valor,
                data_transacao=receita.data_recebimento,
                status="realizado",
                fonte=receita.fonte,
            )

            receita.transacao = t
            receita.status = "arrecadada"
            if commit:
                receita.save()
            return receita


class EmentarioDespesaUploadForm(forms.Form):
    exercicio = forms.ModelChoiceField(
        queryset=Exercicio.objects.none(),
        required=True,
        label="Exercício Financeiro",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )
    arquivo = forms.FileField(
        label="Arquivo de Ementário",
        required=True,
        widget=forms.FileInput(
            attrs={
                "class": (
                    "block w-full text-gray-700 px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=self.cliente,
        )


class EmentarioDespesaForm(forms.ModelForm):
    exercicio = forms.ModelChoiceField(
        queryset=Exercicio.objects.none(),
        required=True,
        label="Exercício",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )

    class Meta:
        model = EmentarioDespesa
        fields = ["exercicio"]

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=self.cliente,
        )

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.cliente = self.cliente
        obj.save()
        return obj


class EmentarioDespesaItemForm(forms.ModelForm):
    class Meta:
        model = EmentarioDespesaItem
        fields = ["codigo", "especificacao", "codigo_superior", "escrituracao"]


class LiquidacaoAnexoForm(forms.Form):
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
    descricao = forms.CharField(
        required=True,
        label="Descrição",
        widget=forms.Textarea(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
                "rows": 2,
            },
        ),
    )
    tipo = forms.ChoiceField(
        choices=DOCUMENTO_TIPO_CHOICES,
        required=True,
        label="Tipo",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )


class RetencaoFonteForm(forms.Form):
    tipo = forms.ModelChoiceField(
        queryset=TipoRetencaoFonte.objects.none(),
        required=True,
        label="Tipo de Retenção",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )
    percentual = forms.DecimalField(
        required=True,
        label="Percentual",
        min_value=0,
        max_value=100,
        widget=forms.NumberInput(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
                "step": "0.01",
            },
        ),
    )

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        if self.cliente:
            self.fields["tipo"].queryset = TipoRetencaoFonte.objects.filter(
                cliente=self.cliente,
                status="ativo",
            )

    def clean(self):
        cleaned_data = super().clean()
        if not self.formset:
            return cleaned_data

        current_tipo = cleaned_data.get("tipo")
        if not current_tipo:
            return cleaned_data

        for form in self.formset.forms:
            if form == self:
                continue
            if not hasattr(form, "cleaned_data"):
                continue
            if form.cleaned_data.get("DELETE", False):
                continue
            if form.cleaned_data.get("tipo") == current_tipo:
                msg = (
                    "Este tipo de retenção já foi selecionado em outro campo."
                )
                raise forms.ValidationError(msg)

        return cleaned_data


class FundoMunicipalForm(forms.ModelForm):
    class Meta:
        model = FundoMunicipal
        fields = ["nome", "descricao"]
        widgets = {
            "nome": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                    "placeholder": "Digite o nome do fundo municipal",
                },
            ),
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "rows": 3,
                    "placeholder": "Digite uma descrição opcional",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()

        if self.cliente and self.cliente.tipo == "consorcio":
            msg = "Fundos Municipais não são permitidos para Consórcios"
            raise ValidationError(msg)

        return cleaned_data

    def save(self, commit=True):
        fundo = super().save(commit=False)
        fundo.cliente = self.cliente
        if commit:
            fundo.save()
        return fundo


class DespesaForm(forms.ModelForm):
    fornecedor = forms.ModelChoiceField(
        queryset=Fornecedor.objects.none(),
        required=False,
        label="Fornecedor",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )
    categoria = forms.ModelChoiceField(
        queryset=EmentarioDespesaItem.objects.none(),
        required=True,
        label="Categoria de Despesa",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )
    contrato = forms.ModelChoiceField(
        queryset=Contrato.objects.none(),
        required=False,
        label="Contrato",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )
    exercicio = forms.ModelChoiceField(
        queryset=Exercicio.objects.none(),
        required=True,
        label="Exercício",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )

    class Meta:
        model = Despesa
        fields = [
            "descricao",
            "valor_total",
            "exercicio",
            "fornecedor",
            "contrato",
            "categoria",
            "tipo_despesa",
        ]
        localized_fields = ("valor_total",)
        widgets = {
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "rows": 3,
                },
            ),
            "valor_total": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
            "tipo_despesa": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
        }
        labels = {
            "tipo_despesa": "Tipo de Despesa",
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = self.cliente
        self.fields["fornecedor"].queryset = Fornecedor.objects.filter(
            cliente=self.cliente,
        )
        self.fields[
            "categoria"
        ].queryset = EmentarioDespesaItem.objects.filter(
            ementario__cliente=self.cliente,
        )
        self.fields["contrato"].queryset = Contrato.objects.filter(
            cliente=self.cliente,
        )
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=self.cliente,
        )
        # Remover tipo_despesa se o cliente não for consorcio
        if self.cliente and getattr(self.cliente, "tipo", None) != "consorcio":
            self.fields.pop("tipo_despesa", None)

    def clean(self):
        cleaned_data = super().clean()
        contrato = cleaned_data.get("contrato")
        valor_total = cleaned_data.get("valor_total")

        if contrato and valor_total:
            despesas_empenhadas = (
                Despesa.objects.filter(
                    contrato=contrato,
                    cliente=self.cliente,
                ).aggregate(total_empenhado=Sum("valor_total"))[
                    "total_empenhado"
                ]
                or 0
            )

            soma_total = despesas_empenhadas + valor_total

            if valor_total > contrato.valor_total:
                msg = "O valor excede o valor total do contrato"
                raise ValidationError(msg)
            if soma_total > contrato.valor_total:
                msg = "Este contrato já foi totalmente empenhado"
                raise ValidationError(msg)

        return cleaned_data


class EmpenhoForm(forms.ModelForm):
    exercicio = forms.ModelChoiceField(
        queryset=Exercicio.objects.none(),
        required=True,
        label="Exercício Financeiro",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )

    class Meta:
        model = Empenho
        fields = ["codigo", "valor_empenhado", "data_empenho", "exercicio"]
        localized_fields = ("valor_empenhado",)
        widgets = {
            "codigo": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                    "placeholder": "Digite o código do empenho",
                },
            ),
            "valor_empenhado": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
            "data_empenho": forms.DateInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm"
                    ),
                    "type": "date",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        self.despesa = kwargs.pop("despesa", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = self.cliente
        self.instance.despesa = self.despesa
        self.fields["exercicio"].queryset = Exercicio.objects.filter(
            cliente=self.cliente,
        )

    def clean_codigo(self):
        codigo = self.cleaned_data.get("codigo")
        exercicio = self.cleaned_data.get("exercicio")

        if not codigo:
            msg = "O código do empenho é obrigatório"
            raise forms.ValidationError(msg)

        if (
            Empenho.objects.filter(
                cliente=self.cliente,
                exercicio=exercicio,
                codigo=codigo,
            )
            .exclude(pk=self.instance.pk if self.instance.pk else None)
            .exists()
        ):
            msg = "Já existe um empenho com este código para este exercício"
            raise forms.ValidationError(msg)

        return codigo

    def clean_valor_empenhado(self):
        valor_empenhado = self.cleaned_data.get("valor_empenhado")

        if not self.despesa:
            return valor_empenhado

        if valor_empenhado > self.despesa.valor_total:
            msg = "O valor excede o valor total da despesa"
            raise forms.ValidationError(
                msg,
            )

        empenhos_realizados = (
            Empenho.objects.filter(
                despesa=self.despesa,
                cliente=self.cliente,
            )
            .exclude(
                pk=self.instance.pk if self.instance.pk else None,
            )
            .aggregate(total_empenhado=Sum("valor_empenhado"))[
                "total_empenhado"
            ]
            or 0
        )

        if empenhos_realizados == self.despesa.valor_total:
            msg = "Esta despesa já foi totalmente empenhada"
            raise forms.ValidationError(
                msg,
            )

        soma_total = empenhos_realizados + valor_empenhado
        if soma_total > self.despesa.valor_total:
            msg = "O valor empenhado não pode exceder o valor da despesa"
            raise forms.ValidationError(
                msg,
            )

        return valor_empenhado

    def clean_data_empenho(self):
        data_empenho = self.cleaned_data.get("data_empenho")

        if not data_empenho:
            return data_empenho

        if data_empenho > timezone.now().date():
            msg = "A data do empenho não pode ser futura"
            raise forms.ValidationError(
                msg,
            )

        return data_empenho


class AditivoContratoForm(forms.ModelForm):
    arquivo_aditivo_assinado_file = forms.FileField(
        required=True,
        label="Arquivo do Aditivo Assinado",
    )
    arquivo_publicacao_file = forms.FileField(
        required=True,
        label="Arquivo de Publicação",
    )

    class Meta:
        model = AditivoContrato
        fields = ["nova_data_inicio", "nova_data_fim"]

    def __init__(self, *args, **kwargs):
        self.contrato = kwargs.pop("contrato", None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        aditivo = super().save(commit=False)
        aditivo.contrato = self.contrato

        if commit:
            arquivo_assinado = self.cleaned_data.get(
                "arquivo_aditivo_assinado_file",
            )
            arquivo_aditivo = Arquivo.objects.create(
                cliente=self.contrato.cliente,
                arquivo=arquivo_assinado,
                nome_original=arquivo_assinado.name,
            )
            aditivo.arquivo_aditivo_assinado = arquivo_aditivo

            arquivo_publicacao = self.cleaned_data.get(
                "arquivo_publicacao_file",
            )
            arquivo_pub = Arquivo.objects.create(
                cliente=self.contrato.cliente,
                arquivo=arquivo_publicacao,
                nome_original=arquivo_publicacao.name,
            )
            aditivo.arquivo_publicacao = arquivo_pub

            aditivo.save()

        return aditivo


class ReceitaAnexoForm(forms.Form):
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
    descricao = forms.CharField(
        required=True,
        label="Descrição",
        widget=forms.Textarea(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
                "rows": 2,
            },
        ),
    )
    tipo = forms.ChoiceField(
        choices=DOCUMENTO_TIPO_CHOICES,
        required=True,
        label="Tipo",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )


class PagamentoAnexoForm(forms.Form):
    arquivo = forms.FileField(
        label="Arquivo",
        required=True,
        widget=forms.FileInput(
            attrs={
                "class": (
                    "block w-full text-gray-700 px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )
    descricao = forms.CharField(
        required=True,
        label="Descrição",
        widget=forms.Textarea(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
                "rows": 2,
            },
        ),
    )
    tipo = forms.ChoiceField(
        choices=DOCUMENTO_TIPO_CHOICES,
        required=True,
        label="Tipo",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )


class ContaBancariaFonteReceitaForm(forms.Form):
    fonte_receita = forms.ModelChoiceField(
        queryset=FonteReceita.objects.none(),
        empty_label="Selecione uma fonte",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
        required=True,
        label="Fonte de Receita",
    )

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        if cliente:
            self.fields[
                "fonte_receita"
            ].queryset = FonteReceita.objects.filter(cliente=cliente)


class ContaBancariaVinculoFundoMunicipalForm(forms.Form):
    fundo_municipal = forms.ModelChoiceField(
        queryset=FundoMunicipal.objects.none(),
        empty_label="Selecione um fundo municipal",
        widget=AutocompleteWidget(
            reverse_lazy("financeiro:fundo_municipal_autocomplete"),
        ),
        required=True,
        label="Fundo Municipal",
    )

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        if self.cliente and self.cliente.tipo == "consorcio":
            del self.fields["fundo_municipal"]
        else:
            self.fields[
                "fundo_municipal"
            ].queryset = FundoMunicipal.objects.filter(
                cliente=self.cliente,
            )


class FundoMunicipalUpdateForm(forms.ModelForm):
    class Meta:
        model = FundoMunicipal
        fields = ["descricao", "status"]
        widgets = {
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "rows": 3,
                    "placeholder": "Digite uma descrição opcional",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
        }


class FornecedorUpdateForm(forms.ModelForm):
    class Meta:
        model = Fornecedor
        fields = ["email", "telefone", "regime_tributacao"]
        widgets = {
            "email": forms.EmailInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "telefone": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
            "regime_tributacao": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm"
                    ),
                },
            ),
        }


class DespesaAnexoForm(forms.Form):
    arquivo = forms.FileField(
        label="Arquivo",
        required=True,
        widget=forms.FileInput(
            attrs={
                "class": (
                    "block w-full text-gray-700 px-3 py-2 "
                    "border border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm"
                ),
            },
        ),
    )
    descricao = forms.CharField(
        required=True,
        label="Descrição",
        widget=forms.Textarea(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
                "rows": 2,
            },
        ),
    )
    tipo = forms.ChoiceField(
        choices=DOCUMENTO_TIPO_CHOICES,
        required=True,
        label="Tipo",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )


class TipoRetencaoFonteForm(forms.ModelForm):
    class Meta:
        model = TipoRetencaoFonte
        fields = [
            "nome",
            "descricao",
            "percentual",
            "esfera",
            "conta_bancaria_destino",
            "fonte_receita_destino",
            "status",
        ]
        labels = {
            "fonte_receita_destino": (
                "Fonte de Receita que será vinculada a retenção"
            ),
        }
        widgets = {
            "nome": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "rows": 3,
                },
            ),
            "percentual": forms.NumberInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "step": "0.01",
                },
            ),
            "esfera": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "conta_bancaria_destino": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "fonte_receita_destino": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente
        self.fields[
            "conta_bancaria_destino"
        ].queryset = ContaBancaria.objects.filter(
            cliente=cliente,
        )
        if self.data.get("conta_bancaria_destino"):
            try:
                conta_id = self.data.get("conta_bancaria_destino")
                conta = get_object_or_404(
                    ContaBancaria,
                    cliente=cliente,
                    pk=conta_id,
                )
                self.fields[
                    "fonte_receita_destino"
                ].queryset = FonteReceita.objects.filter(
                    cliente=cliente,
                    relacoes_contas_bancarias__conta_bancaria=conta,
                )
            except Exception:
                self.fields[
                    "fonte_receita_destino"
                ].queryset = FonteReceita.objects.none()


class TipoRetencaoFonteUpdateForm(forms.ModelForm):
    class Meta:
        model = TipoRetencaoFonte
        fields = ["descricao", "percentual", "status"]
        widgets = {
            "descricao": forms.Textarea(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "rows": 3,
                    "placeholder": "Digite uma descrição",
                },
            ),
            "percentual": forms.NumberInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                    "placeholder": "Digite o percentual",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
        }

    def clean_status(self):
        value = self.cleaned_data.get("status")

        if self.instance.status == "ativo" and value == "inativo":
            if RetencaoFonte.objects.filter(
                tipo=self.instance,
                status="aberto",
            ).exists():
                msg = (
                    "Não é possível inativar este tipo "
                    "de retenção pois existem retenções em aberto"
                )
                raise forms.ValidationError(msg)

        return value


class IndiceMinimoInvestimentoDespesaForm(forms.ModelForm):
    class Meta:
        model = IndiceMinimoInvestimentoDespesa
        fields = ["nome", "conta", "percentual"]
        widgets = {
            "nome": forms.TextInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "conta": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                },
            ),
            "percentual": forms.NumberInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "step": "0.01",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente", None)
        item_despesa = kwargs.pop("item_despesa", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = cliente
        self.instance.despesa = item_despesa
        self.fields["conta"].queryset = ContaBancaria.objects.filter(
            cliente=cliente,
        )

    def clean_percentual(self):
        percentual_maximo = 100
        percentual = self.cleaned_data.get("percentual")
        if not percentual:
            error = "Percentual deve ser um valor válido"
            raise forms.ValidationError(error)

        indices_somados = (
            IndiceMinimoInvestimentoDespesa.objects.filter(
                cliente=self.instance.cliente,
                despesa=self.instance.despesa,
            ).aggregate(total=Sum("percentual"))["total"]
            or 0
        )
        if indices_somados + percentual > percentual_maximo:
            error = "Esse item de ementário já foi totalmente indexado"
            raise forms.ValidationError(error)

        return percentual


class RetencaoFonteCreateForm(forms.ModelForm):
    tipo = forms.ModelChoiceField(
        queryset=TipoRetencaoFonte.objects.none(),
        required=True,
        label="Tipo de Retenção",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )

    class Meta:
        model = RetencaoFonte
        fields = [
            "tipo",
            "percentual",
            "status",
        ]
        widgets = {
            "percentual": forms.NumberInput(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 "
                        "border border-gray-300 rounded-lg shadow-sm "
                        "focus:ring-2 focus:ring-blue-500 "
                        "sm:text-sm"
                    ),
                    "step": "0.01",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": (
                        "block w-full px-3 py-2 border border-gray-300 "
                        "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                        "focus:ring-blue-500 focus:border-transparent "
                        "sm:text-sm "
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        liquidacao = kwargs.pop("liquidacao", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = liquidacao.cliente
        self.instance.liquidacao = liquidacao
        self.fields["tipo"].queryset = TipoRetencaoFonte.objects.filter(
            cliente=liquidacao.cliente,
        )
        # Set default status to "aberto"
        self.initial["status"] = "aberto"

    def save(self, commit: bool = True):
        retencao = super().save(commit=False)
        if commit:
            valor = retencao.liquidacao.valor_liquidado * (
                retencao.percentual / 100
            )
            retencao.valor = valor
            retencao.save()
        return retencao


class DespesaFuncionarioForm(forms.ModelForm):
    """Form para vincular funcionários a despesas de pessoal."""

    funcionario = forms.ModelChoiceField(
        queryset=Funcionario.objects.none(),
        required=True,
        label="Funcionário",
        widget=forms.Select(
            attrs={
                "class": (
                    "block w-full px-3 py-2 border border-gray-300 "
                    "rounded-lg shadow-sm focus:outline-none focus:ring-2 "
                    "focus:ring-blue-500 focus:border-transparent "
                    "sm:text-sm "
                ),
            },
        ),
    )

    class Meta:
        model = DespesaFuncionario
        fields = ["funcionario", "valor_vinculado"]
        localized_fields = ("valor_vinculado",)
        labels = {
            "valor_vinculado": "Valor Vinculado",
        }
        widgets = {
            "valor_vinculado": forms.TextInput(
                attrs={
                    "class": (
                        "mask-valor block w-full px-3 py-2 border "
                        "border-gray-300 rounded-lg shadow-sm focus:ring-2 "
                        "focus:ring-blue-500 sm:text-sm "
                    ),
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        self.cliente = kwargs.pop("cliente", None)
        self.despesa = kwargs.pop("despesa", None)
        super().__init__(*args, **kwargs)
        self.instance.cliente = self.cliente
        self.instance.despesa = self.despesa

        if self.cliente:
            self.fields["funcionario"].queryset = Funcionario.objects.filter(
                cliente=self.cliente,
                status="ativo",
            )

    def clean(self):
        cleaned_data = super().clean()
        funcionario = cleaned_data.get("funcionario")

        if not funcionario:
            return cleaned_data

        # Verificar se o funcionário já está vinculado a esta despesa
        if (
            self.despesa
            and DespesaFuncionario.objects.filter(
                despesa=self.despesa,
                funcionario=funcionario,
            )
            .exclude(pk=self.instance.pk if self.instance.pk else None)
            .exists()
        ):
            self.add_error(
                "funcionario",
                "Este funcionário já está vinculado a esta despesa.",
            )

        return cleaned_data
