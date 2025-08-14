from datetime import datetime
from decimal import Decimal
from typing import Any

import pandas as pd
import pytz
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db import IntegrityError
from django.db import transaction
from django.db.models import Q
from django.db.models import Sum
from django.forms import formset_factory
from django.forms import modelformset_factory
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import render
from django.urls import reverse
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.views.generic import DeleteView
from django.views.generic import DetailView
from django.views.generic import ListView
from django.views.generic import TemplateView
from django.views.generic import UpdateView
from django.views.generic import View

from suapre.comum.forms import DocumentoFiscalForm
from suapre.comum.models import Arquivo
from suapre.comum.models import DocumentoFiscal
from suapre.comum.models import Funcionario
from suapre.comum.views import AutocompleteView
from suapre.usuario.utils import get_safe_user

from .forms import AditivoContratoForm
from .forms import ContaBancariaFonteReceitaForm
from .forms import ContaBancariaForm
from .forms import ContaBancariaVinculoFundoMunicipalForm
from .forms import ContratoForm
from .forms import ContratoUpdateForm
from .forms import DespesaAnexoForm
from .forms import DespesaForm
from .forms import DespesaFuncionarioForm
from .forms import EmentarioDespesaForm
from .forms import EmentarioDespesaItemForm
from .forms import EmentarioDespesaUploadForm
from .forms import EmpenhoForm
from .forms import ExercicioForm
from .forms import FonteReceitaForm
from .forms import FornecedorForm
from .forms import FornecedorUpdateForm
from .forms import FuncionarioForm
from .forms import FundoMunicipalForm
from .forms import FundoMunicipalUpdateForm
from .forms import IndiceMinimoInvestimentoDespesaForm
from .forms import LiquidacaoAnexoForm
from .forms import LiquidacaoForm
from .forms import PagamentoAnexoForm
from .forms import PagamentoForm

from .forms import ReceitaAnexoForm
from .forms import ReceitaForm
from .forms import RetencaoFonteCreateForm
from .forms import TipoRetencaoFonteForm
from .forms import TipoRetencaoFonteUpdateForm
from .models import CONTRATO_STATUS_CHOICES
from .models import LICITACAO_TIPO_CHOICES
from .models import ContaBancaria
from .models import ContaBancariaFonteReceita
from .models import Contrato
from .models import Despesa
from .models import DespesaAnexo
from .models import DespesaFuncionario
from .models import EmentarioDespesa
from .models import EmentarioDespesaItem
from .models import Empenho
from .models import EmpenhoDocumentoFiscal
from .models import Exercicio
from .models import FonteReceita
from .models import Fornecedor
from .models import FundoMunicipal
from .models import IndiceMinimoInvestimentoReceita
from .models import Liquidacao
from .models import LiquidacaoAnexo
from .models import Pagamento
from .models import PagamentoAnexo
from .models import Receita
from .models import ReceitaAnexo
from .models import RetencaoFonte
from .models import RetencaoFonteTransacaoFinanceira
from .models import TipoRetencaoFonte
from .models import TransacaoFinanceira

FUNCIONARIO_STATUS_CHOICES = [
    ("ativo", "Ativo"),
    ("inativo", "Inativo"),
]


class ExercicioListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Exercicio
    template_name = "financeiro/exercicios_list.html"
    context_object_name = "exercicios"
    permission_required = ("financeiro.view_exercicio",)
    paginate_by = 10

    def get_queryset(self):
        queryset = Exercicio.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por ano
        ano = self.request.GET.get("ano", "")
        if ano:
            try:
                ano_int = int(ano)
                queryset = queryset.filter(ano=ano_int)
            except (ValueError, TypeError):
                pass

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        # Filtro por data de criação início
        criado_em_inicio = self.request.GET.get("criado_em_inicio", "")
        if criado_em_inicio:
            try:
                data_inicio = datetime.strptime(criado_em_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação fim
        criado_em_fim = self.request.GET.get("criado_em_fim", "")
        if criado_em_fim:
            try:
                data_fim = datetime.strptime(criado_em_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__lte=data_fim)
            except (ValueError, TypeError):
                pass

        return queryset.order_by("-ano")


class ExercicioCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = ExercicioForm
    template_name = "financeiro/exercicios_form.html"
    success_url = reverse_lazy("financeiro:exercicios_list")
    permission_required = ("financeiro.add_exercicio",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, "Exercício cadastrado com sucesso")
            return response
        except Exception as e:
            messages.error(self.request, f"Erro ao cadastrar exercício: {e!s}")
            return self.form_invalid(form)


class FornecedorListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = Fornecedor
    template_name = "financeiro/fornecedores_list.html"
    context_object_name = "fornecedores"
    permission_required = ("financeiro.view_fornecedor",)
    paginate_by = 10

    def get_queryset(self):
        queryset = Fornecedor.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por nome
        nome = self.request.GET.get("nome", "")
        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        # Filtro por CPF
        cpf = self.request.GET.get("cpf", "")
        if cpf:
            queryset = queryset.filter(cpf__icontains=cpf)

        # Filtro por CNPJ
        cnpj = self.request.GET.get("cnpj", "")
        if cnpj:
            queryset = queryset.filter(cnpj__icontains=cnpj)

        # Filtro por email
        email = self.request.GET.get("email", "")
        if email:
            queryset = queryset.filter(email__icontains=email)

        # Filtro por telefone
        telefone = self.request.GET.get("telefone", "")
        if telefone:
            queryset = queryset.filter(telefone__icontains=telefone)

        # Filtro por regime de tributação
        regime_tributacao = self.request.GET.get("regime_tributacao", "")
        if regime_tributacao:
            queryset = queryset.filter(regime_tributacao=regime_tributacao)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class FornecedorCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = FornecedorForm
    template_name = "financeiro/fornecedores_form.html"
    success_url = reverse_lazy("financeiro:fornecedores_list")
    permission_required = ("financeiro.add_fornecedor",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, "Fornecedor cadastrado com sucesso")
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar fornecedor: {e!s}",
            )
            return self.form_invalid(form)


class ContaBancariaListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = ContaBancaria
    template_name = "financeiro/contas_bancarias_list.html"
    context_object_name = "contas_bancarias"
    permission_required = ("financeiro.view_contabancaria",)
    paginate_by = 10

    def get_queryset(self):
        queryset = ContaBancaria.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por banco
        banco = self.request.GET.get("banco", "")
        if banco:
            queryset = queryset.filter(banco__icontains=banco)

        # Filtro por agência
        agencia = self.request.GET.get("agencia", "")
        if agencia:
            queryset = queryset.filter(agencia__icontains=agencia)

        # Filtro por número da conta
        numero = self.request.GET.get("numero", "")
        if numero:
            queryset = queryset.filter(numero__icontains=numero)

        # Filtro por saldo mínimo
        saldo_min = self.request.GET.get("saldo_min", "")
        if saldo_min:
            try:
                saldo_min = Decimal(saldo_min)
                queryset = queryset.filter(saldo_atual__gte=saldo_min)
            except (ValueError, TypeError):
                pass

        # Filtro por saldo máximo
        saldo_max = self.request.GET.get("saldo_max", "")
        if saldo_max:
            try:
                saldo_max = Decimal(saldo_max)
                queryset = queryset.filter(saldo_atual__lte=saldo_max)
            except (ValueError, TypeError):
                pass

        # Filtro por descrição
        descricao = self.request.GET.get("descricao", "")
        if descricao:
            queryset = queryset.filter(descricao__icontains=descricao)

        # Filtro por receita vinculada
        receita_vinculada = self.request.GET.get("receita_vinculada", "")
        if receita_vinculada:
            # Usando o campo correto e_receita_vinculada
            queryset = queryset.filter(e_receita_vinculada=(receita_vinculada == "true"))

        # Debug: verificar se há contas sem pk
        for conta in queryset:
            if not conta.pk or conta.pk == "":
                print(f"AVISO: Conta bancária sem pk válido encontrada: {conta}")
                print(f"  - PK: {conta.pk}")
                print(f"  - ID: {getattr(conta, 'id', 'N/A')}")
                print(f"  - Banco: {getattr(conta, 'banco', 'N/A')}")
                print(f"  - Tipo PK: {type(conta.pk)}")
            elif conta.pk == 0:
                print(f"AVISO: Conta bancária com pk=0 encontrada: {conta}")

        return queryset


class ContaBancariaCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = ContaBancariaForm
    template_name = "financeiro/contas_bancarias_form.html"
    success_url = reverse_lazy("financeiro:contas_bancarias_list")
    permission_required = ("financeiro.add_contabancaria",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Conta bancária cadastrada com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar conta bancária: {e!s}",
            )
            return self.form_invalid(form)


class EmentarioDespesaListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = EmentarioDespesa
    template_name = "financeiro/ementario_despesa_list.html"
    context_object_name = "objects"
    permission_required = ("financeiro.view_ementariodespesa",)
    paginate_by = 10

    def get_queryset(self):
        queryset = EmentarioDespesa.objects.filter(
            exercicio__cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por exercício
        exercicio = self.request.GET.get("exercicio", "")
        if exercicio:
            try:
                exercicio_ano = int(exercicio)
                queryset = queryset.filter(exercicio__ano=exercicio_ano)
            except (ValueError, TypeError):
                pass

        return queryset


class EmentarioDespesaUploadView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    template_name = "financeiro/ementario_despesa_upload.html"
    permission_required = ("financeiro.add_ementariodespesa",)

    def get(self, request):
        form = EmentarioDespesaUploadForm(cliente=request.cliente)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = EmentarioDespesaUploadForm(
            request.POST,
            request.FILES,
            cliente=request.cliente,
        )
        if form.is_valid():
            file = form.cleaned_data["arquivo"]
            year = form.cleaned_data["exercicio"]

            try:
                ementario_df = pd.read_excel(file)

                with transaction.atomic():
                    for _, row in ementario_df.iterrows():
                        EmentarioDespesa.objects.create(
                            codigo=row["Codigo"],
                            especificacao=row["Especificacao"],
                            codigo_superior=row.get("Codigo Superior", None),
                            escrituracao=row["Escrituracao"],
                            exercicio=year,
                            cliente=request.cliente,
                        )
                messages.success(
                    self.request,
                    "Ementário cadastrado com sucesso",
                )
            except Exception as e:
                messages.error(request, f"Erro ao processar o arquivo: {e}")
        return render(request, self.template_name, {"form": form})


class EmentarioDespesaDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = EmentarioDespesa
    template_name = "financeiro/ementario_despesa_detail.html"
    context_object_name = "ementario"
    permission_required = ("financeiro.view_ementariodespesa",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


class FonteReceitaListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = FonteReceita
    template_name = "financeiro/fontes_receita_list.html"
    context_object_name = "fontes_receita"
    paginate_by = 10
    permission_required = ("financeiro.view_fontereceita",)

    def get_queryset(self):
        queryset = FonteReceita.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por sigla
        sigla = self.request.GET.get("sigla", "")
        if sigla:
            queryset = queryset.filter(sigla__icontains=sigla)

        # Filtro por nome
        nome = self.request.GET.get("nome", "")
        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        # Filtro por código
        codigo = self.request.GET.get("codigo", "")
        if codigo:
            queryset = queryset.filter(codigo__icontains=codigo)

        # Debug: verificar se há fontes sem pk
        for fonte in queryset:
            if not fonte.pk or fonte.pk == "":
                print(f"AVISO: Fonte de receita sem pk válido encontrada: {fonte}")
                print(f"  - PK: {fonte.pk}")
                print(f"  - ID: {getattr(fonte, 'id', 'N/A')}")
                print(f"  - Nome: {getattr(fonte, 'nome', 'N/A')}")
                print(f"  - Tipo PK: {type(fonte.pk)}")
            elif fonte.pk == 0:
                print(f"AVISO: Fonte de receita com pk=0 encontrada: {fonte}")

        return queryset


class FonteReceitaCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = FonteReceitaForm
    template_name = "financeiro/fontes_receita_form.html"
    success_url = reverse_lazy("financeiro:fontes_receita_list")
    permission_required = ("financeiro.add_fontereceita",)

    def form_valid(self, form):
        try:
            form.instance.cliente = get_safe_user(self.request).cliente
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Fonte de receita cadastrada com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar fonte de receita: {e!s}",
            )
            return self.form_invalid(form)


class ContratoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Contrato
    template_name = "financeiro/contratos_list.html"
    context_object_name = "contratos"
    permission_required = ("financeiro.view_contrato",)
    paginate_by = 10

    def get_queryset(self):
        queryset = Contrato.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por fornecedor
        fornecedor = self.request.GET.get("fornecedor", "")
        if fornecedor:
            queryset = queryset.filter(fornecedor__nome__icontains=fornecedor)

        # Filtro por descrição
        descricao = self.request.GET.get("descricao", "")
        if descricao:
            queryset = queryset.filter(descricao__icontains=descricao)

        # Filtro por valor mínimo
        valor_min = self.request.GET.get("valor_min", "")
        if valor_min:
            try:
                valor_min = Decimal(valor_min)
                queryset = queryset.filter(valor_total__gte=valor_min)
            except (ValueError, TypeError):
                pass

        # Filtro por valor máximo
        valor_max = self.request.GET.get("valor_max", "")
        if valor_max:
            try:
                valor_max = Decimal(valor_max)
                queryset = queryset.filter(valor_total__lte=valor_max)
            except (ValueError, TypeError):
                pass

        # Filtro por saldo mínimo
        saldo_min = self.request.GET.get("saldo_min", "")
        if saldo_min:
            try:
                saldo_min = Decimal(saldo_min)
                queryset = queryset.filter(saldo__gte=saldo_min)
            except (ValueError, TypeError):
                pass

        # Filtro por saldo máximo
        saldo_max = self.request.GET.get("saldo_max", "")
        if saldo_max:
            try:
                saldo_max = Decimal(saldo_max)
                queryset = queryset.filter(saldo__lte=saldo_max)
            except (ValueError, TypeError):
                pass

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        # Filtro por data de início início
        data_inicio_inicio = self.request.GET.get("data_inicio_inicio", "")
        if data_inicio_inicio:
            try:
                data_inicio = datetime.strptime(data_inicio_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(data_inicio__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de início fim
        data_inicio_fim = self.request.GET.get("data_inicio_fim", "")
        if data_inicio_fim:
            try:
                data_fim = datetime.strptime(data_inicio_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(data_inicio__lte=data_fim)
            except (ValueError, TypeError):
                pass

        # Filtro por data de fim início
        data_fim_inicio = self.request.GET.get("data_fim_inicio", "")
        if data_fim_inicio:
            try:
                data_inicio = datetime.strptime(data_fim_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(data_fim__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de fim fim
        data_fim_fim = self.request.GET.get("data_fim_fim", "")
        if data_fim_fim:
            try:
                data_fim = datetime.strptime(data_fim_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(data_fim__lte=data_fim)
            except (ValueError, TypeError):
                pass

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["LICITACAO_TIPO_CHOICES"] = LICITACAO_TIPO_CHOICES
        context["CONTRATO_STATUS_CHOICES"] = CONTRATO_STATUS_CHOICES
        return context


class ContratoCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = ContratoForm
    template_name = "financeiro/contratos_form.html"
    success_url = reverse_lazy("financeiro:contratos_list")
    permission_required = ("financeiro.add_contrato",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Contrato salvo com sucesso",
            )
        except IntegrityError as e:
            messages.error(
                self.request,
                f"Erro ao salvar contrato: {e!s}",
            )
            return self.form_invalid(form)
        else:
            return response


class ContratoDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Contrato
    template_name = "financeiro/contratos_detail.html"
    context_object_name = "contrato"
    permission_required = ("financeiro.view_contrato",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["anexos"] = self.object.anexos.all()
        context["aditivos"] = self.object.aditivos.all()
        return context


class ContratoUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = Contrato
    form_class = ContratoUpdateForm
    template_name = "financeiro/contrato_update.html"
    context_object_name = "contrato"
    permission_required = ("financeiro.change_contrato",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def form_valid(self, form):
        messages.success(
            self.request,
            "Contrato atualizado com sucesso",
        )
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:contrato_detail",
            kwargs={"pk": self.object.pk},
        )


class DespesaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Despesa
    template_name = "financeiro/despesa_list.html"
    context_object_name = "despesas"
    paginate_by = 10
    permission_required = ("financeiro.view_despesa",)

    def get_queryset(self):
        queryset = Despesa.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por tipo
        tipo = self.request.GET.get("tipo", "")
        if tipo:
            queryset = queryset.filter(tipo_despesa=tipo)

        # Filtro por descrição
        descricao = self.request.GET.get("descricao", "")
        if descricao:
            queryset = queryset.filter(descricao__icontains=descricao)

        # Filtro por valor mínimo
        valor_min = self.request.GET.get("valor_min", "")
        if valor_min:
            try:
                valor_min = Decimal(valor_min)
                queryset = queryset.filter(valor_total__gte=valor_min)
            except (ValueError, TypeError):
                pass

        # Filtro por valor máximo
        valor_max = self.request.GET.get("valor_max", "")
        if valor_max:
            try:
                valor_max = Decimal(valor_max)
                queryset = queryset.filter(valor_total__lte=valor_max)
            except (ValueError, TypeError):
                pass

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        # Filtro por data de criação início
        data_criacao_inicio = self.request.GET.get("data_criacao_inicio", "")
        if data_criacao_inicio:
            try:
                data_inicio = datetime.strptime(data_criacao_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação fim
        data_criacao_fim = self.request.GET.get("data_criacao_fim", "")
        if data_criacao_fim:
            try:
                data_fim = datetime.strptime(data_criacao_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__lte=data_fim)
            except (ValueError, TypeError):
                pass

        return queryset


class LiquidacaoListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = Liquidacao
    template_name = "financeiro/liquidacao_list.html"
    context_object_name = "liquidacoes"
    paginate_by = 10
    permission_required = ("financeiro.view_liquidacao",)

    def get_queryset(self):
        queryset = Liquidacao.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por código
        codigo = self.request.GET.get("codigo", "")
        if codigo:
            queryset = queryset.filter(codigo__icontains=codigo)

        # Filtro por despesa
        despesa = self.request.GET.get("despesa", "")
        if despesa:
            queryset = queryset.filter(despesa__descricao__icontains=despesa)

        # Filtro por fornecedor
        fornecedor = self.request.GET.get("fornecedor", "")
        if fornecedor:
            queryset = queryset.filter(fornecedor__nome__icontains=fornecedor)

        # Filtro por valor mínimo
        valor_min = self.request.GET.get("valor_min", "")
        if valor_min:
            try:
                valor_min = Decimal(valor_min)
                queryset = queryset.filter(valor_liquidado__gte=valor_min)
            except (ValueError, TypeError):
                pass

        # Filtro por valor máximo
        valor_max = self.request.GET.get("valor_max", "")
        if valor_max:
            try:
                valor_max = Decimal(valor_max)
                queryset = queryset.filter(valor_liquidado__lte=valor_max)
            except (ValueError, TypeError):
                pass

        # Filtro por data de liquidação início
        data_liquidacao_inicio = self.request.GET.get("data_liquidacao_inicio", "")
        if data_liquidacao_inicio:
            try:
                data_inicio = datetime.strptime(data_liquidacao_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(data_liquidacao__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de liquidação fim
        data_liquidacao_fim = self.request.GET.get("data_liquidacao_fim", "")
        if data_liquidacao_fim:
            try:
                data_fim = datetime.strptime(data_liquidacao_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(data_liquidacao__lte=data_fim)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação início
        criada_em_inicio = self.request.GET.get("criada_em_inicio", "")
        if criada_em_inicio:
            try:
                data_inicio = datetime.strptime(criada_em_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(criada_em__date__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação fim
        criada_em_fim = self.request.GET.get("criada_em_fim", "")
        if criada_em_fim:
            try:
                data_fim = datetime.strptime(criada_em_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(criada_em__date__lte=data_fim)
            except (ValueError, TypeError):
                pass

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Note: Liquidacao model doesn't have a status field
        # If you need to filter by some condition, use available fields
        return context


class PagamentoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Pagamento
    template_name = "financeiro/pagamento_list.html"
    context_object_name = "pagamentos"
    paginate_by = 10
    permission_required = ("financeiro.view_pagamento",)

    def get_queryset(self):
        queryset = Pagamento.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por despesa
        despesa = self.request.GET.get("despesa", "")
        if despesa:
            queryset = queryset.filter(despesa__descricao__icontains=despesa)

        # Filtro por fornecedor
        fornecedor = self.request.GET.get("fornecedor", "")
        if fornecedor:
            queryset = queryset.filter(despesa__fornecedor__nome__icontains=fornecedor)

        # Filtro por valor mínimo
        valor_min = self.request.GET.get("valor_min", "")
        if valor_min:
            try:
                valor_min = Decimal(valor_min)
                queryset = queryset.filter(valor_pago__gte=valor_min)
            except (ValueError, TypeError):
                pass

        # Filtro por valor máximo
        valor_max = self.request.GET.get("valor_max", "")
        if valor_max:
            try:
                valor_max = Decimal(valor_max)
                queryset = queryset.filter(valor_pago__lte=valor_max)
            except (ValueError, TypeError):
                pass

        # Filtro por data de pagamento início
        data_pagamento_inicio = self.request.GET.get("data_pagamento_inicio", "")
        if data_pagamento_inicio:
            try:
                data_inicio = datetime.strptime(data_pagamento_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(data_pagamento__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de pagamento fim
        data_pagamento_fim = self.request.GET.get("data_pagamento_fim", "")
        if data_pagamento_fim:
            try:
                data_fim = datetime.strptime(data_pagamento_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(data_pagamento__lte=data_fim)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação início
        criado_em_inicio = self.request.GET.get("criado_em_inicio", "")
        if criado_em_inicio:
            try:
                data_inicio = datetime.strptime(criado_em_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação fim
        criado_em_fim = self.request.GET.get("criado_em_fim", "")
        if criado_em_fim:
            try:
                data_fim = datetime.strptime(criado_em_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__lte=data_fim)
            except (ValueError, TypeError):
                pass

        return queryset


class PagamentoDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Pagamento
    template_name = "financeiro/pagamento_detail.html"
    context_object_name = "pagamento"
    permission_required = ("financeiro.view_pagamento",)

    def get_queryset(self):
        return Pagamento.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )





class DespesaCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = DespesaForm
    template_name = "financeiro/despesa_form.html"
    success_url = reverse_lazy("financeiro:despesas_list")
    permission_required = ("financeiro.add_despesa",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        anexo_formset = formset_factory(
            DespesaAnexoForm,
            extra=1,
            can_delete=True,
        )
        if self.request.POST:
            context["arquivo_formset"] = anexo_formset(
                self.request.POST,
                self.request.FILES,
                prefix="arquivos",
            )
        else:
            context["arquivo_formset"] = anexo_formset(prefix="arquivos")

        # Adicionar formset de funcionários para despesas de pessoal
        funcionario_formset = formset_factory(
            DespesaFuncionarioForm,
            extra=1,
            can_delete=True,
        )
        if self.request.POST:
            context["funcionario_formset"] = funcionario_formset(
                self.request.POST,
                prefix="funcionarios",
                form_kwargs={
                    "cliente": get_safe_user(self.request).cliente,
                    "despesa": None,  # Será definido após salvar a despesa
                },
            )
        else:
            context["funcionario_formset"] = funcionario_formset(
                prefix="funcionarios",
                form_kwargs={
                    "cliente": get_safe_user(self.request).cliente,
                    "despesa": None,
                },
            )

        return context

    def form_valid(self, form):  # noqa: C901
        context = self.get_context_data()
        arquivo_formset = context["arquivo_formset"]
        funcionario_formset = context["funcionario_formset"]
        tipo_despesa = form.cleaned_data.get("tipo_despesa")

        if tipo_despesa == "despesa_pessoal":
            if not funcionario_formset.is_valid():
                messages.error(
                    self.request,
                    "Por favor, corrija os erros nos funcionários vinculados.",
                )
                return self.form_invalid(form)

            has_one_funcionario = any(
                f.cleaned_data and not f.cleaned_data.get("DELETE", False)
                for f in funcionario_formset
            )
            if not has_one_funcionario:
                messages.error(
                    self.request,
                    (
                        "Para despesas de pessoal, "
                        "você deve vincular pelo menos um funcionário."
                    ),
                )
                return self.form_invalid(form)

        if not arquivo_formset.is_valid():
            messages.error(
                self.request,
                "Por favor, corrija os erros nos anexos.",
            )
            return self.form_invalid(form)

        try:
            with transaction.atomic():
                obj = form.save()

                # Process attachments
                for arquivo_form in arquivo_formset:
                    if (
                        arquivo_form.cleaned_data
                        and not arquivo_form.cleaned_data.get("DELETE", False)
                        and arquivo_form.cleaned_data.get("arquivo")
                    ):
                        arquivo_obj = Arquivo(
                            cliente=obj.cliente,
                            arquivo=arquivo_form.cleaned_data["arquivo"],
                            descricao=arquivo_form.cleaned_data["descricao"],
                        )
                        arquivo_obj.save()
                        anexo = DespesaAnexo(
                            cliente=obj.cliente,
                            despesa=obj,
                            arquivo=arquivo_obj,
                            tipo=arquivo_form.cleaned_data["tipo"],
                        )
                        anexo.save()

                # Process funcionários
                if obj.tipo_despesa == "despesa_pessoal":
                    obj.status = Despesa.Status.PROCESSADA
                    obj.save()
                    for funcionario_form in funcionario_formset:
                        if (
                            funcionario_form.cleaned_data
                            and not funcionario_form.cleaned_data.get(
                                "DELETE",
                                False,
                            )
                            and funcionario_form.cleaned_data.get(
                                "funcionario",
                            )
                        ):
                            vinculo = funcionario_form.save(commit=False)
                            vinculo.despesa = obj
                            vinculo.cliente = obj.cliente
                            vinculo.save()

            messages.success(self.request, "Despesa foi salva com sucesso")
            return redirect(
                reverse("financeiro:despesa_detail", kwargs={"pk": obj.pk}),
            )
        except IntegrityError as e:
            messages.error(
                self.request,
                f"Ocorreu um erro ao salvar a despesa: {e}",
            )
            return self.form_invalid(form)


class EmpenhoCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = EmpenhoForm
    template_name = "financeiro/empenho_form.html"
    success_url = reverse_lazy("financeiro:despesas_list")
    permission_required = ("financeiro.add_empenho",)

    def dispatch(self, request, *args, **kwargs):
        self.despesa = get_object_or_404(
            Despesa,
            pk=self.kwargs["pk"],
            cliente=get_safe_user(self.request).cliente,
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.despesa.cliente
        kwargs["despesa"] = self.despesa
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["despesa"] = self.despesa
        documento_fiscal_formset = formset_factory(
            form=DocumentoFiscalForm,
            extra=1,
            can_delete=False,
        )
        if self.request.POST:
            context["documento_fiscal_formset"] = documento_fiscal_formset(
                self.request.POST,
                self.request.FILES,
                prefix="documento_fiscal",
                form_kwargs={"cliente": self.despesa.cliente},
            )
        else:
            context["documento_fiscal_formset"] = documento_fiscal_formset(
                prefix="documento_fiscal",
                form_kwargs={"cliente": self.despesa.cliente},
            )
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        obj = form.save()
        documento_fiscal_formset = context["documento_fiscal_formset"]
        if documento_fiscal_formset.is_valid():
            with transaction.atomic():
                for documento_fiscal_form in documento_fiscal_formset:
                    if (
                        documento_fiscal_form.cleaned_data
                        and not documento_fiscal_form.cleaned_data.get(
                            "DELETE",
                            False,
                        )
                    ):
                        tipo = documento_fiscal_form.cleaned_data.get("tipo")
                        chave = documento_fiscal_form.cleaned_data.get("chave")
                        valor = documento_fiscal_form.cleaned_data.get("valor")
                        anexo = documento_fiscal_form.cleaned_data.get(
                            "arquivo",
                        )
                        numero = documento_fiscal_form.cleaned_data.get(
                            "numero",
                        )

                        arquivo = Arquivo(
                            cliente=obj.cliente,
                            arquivo=anexo,
                        )
                        arquivo.save()

                        docfiscal = DocumentoFiscal(
                            cliente=obj.cliente,
                            tipo=tipo,
                            chave=chave,
                            valor=valor,
                            arquivo=arquivo,
                            numero=numero,
                        )
                        docfiscal.save()

                        EmpenhoDocumentoFiscal.objects.create(
                            empenho=obj,
                            documento_fiscal=docfiscal,
                        )
        messages.success(
            self.request,
            "Empenho cadastrado com sucesso",
        )
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:despesa_detail",
            kwargs={
                "pk": self.despesa.pk,
            },
        )


class EmpenhoDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Empenho
    template_name = "financeiro/empenho_detail.html"
    context_object_name = "empenho"
    permission_required = ("financeiro.view_empenho",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["liquidacoes"] = self.object.liquidacoes.all()
        return context


class EmpenhoListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = Empenho
    template_name = "financeiro/empenho_list.html"
    context_object_name = "empenhos"
    paginate_by = 10
    permission_required = ("financeiro.view_empenho",)

    def get_queryset(self):
        queryset = Empenho.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por código
        codigo = self.request.GET.get("codigo", "")
        if codigo:
            queryset = queryset.filter(codigo__icontains=codigo)

        # Filtro por despesa
        despesa = self.request.GET.get("despesa", "")
        if despesa:
            queryset = queryset.filter(despesa__descricao__icontains=despesa)

        # Filtro por fornecedor
        fornecedor = self.request.GET.get("fornecedor", "")
        if fornecedor:
            queryset = queryset.filter(fornecedor__nome__icontains=fornecedor)

        # Filtro por valor mínimo
        valor_min = self.request.GET.get("valor_min", "")
        if valor_min:
            try:
                valor_min = Decimal(valor_min)
                queryset = queryset.filter(valor_empenhado__gte=valor_min)
            except (ValueError, TypeError):
                pass

        # Filtro por valor máximo
        valor_max = self.request.GET.get("valor_max", "")
        if valor_max:
            try:
                valor_max = Decimal(valor_max)
                queryset = queryset.filter(valor_empenhado__lte=valor_max)
            except (ValueError, TypeError):
                pass

        # Filtro por data de empenho início
        data_empenho_inicio = self.request.GET.get("data_empenho_inicio", "")
        if data_empenho_inicio:
            try:
                data_inicio = datetime.strptime(data_empenho_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(data_empenho__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de empenho fim
        data_empenho_fim = self.request.GET.get("data_empenho_fim", "")
        if data_empenho_fim:
            try:
                data_fim = datetime.strptime(data_empenho_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(data_empenho__lte=data_fim)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação início
        criado_em_inicio = self.request.GET.get("criado_em_inicio", "")
        if criado_em_inicio:
            try:
                data_inicio = datetime.strptime(criado_em_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de criação fim
        criado_em_fim = self.request.GET.get("criado_em_fim", "")
        if criado_em_fim:
            try:
                data_fim = datetime.strptime(criado_em_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(criado_em__date__lte=data_fim)
            except (ValueError, TypeError):
                pass

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Note: Empenho model doesn't have a status field
        # If you need to filter by some condition, use available fields
        return context


class DespesaDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Despesa
    template_name = "financeiro/despesa_detail.html"
    context_object_name = "despesa"
    permission_required = ("financeiro.view_despesa",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        despesa = self.get_object()

        # Adicionar funcionários vinculados se for despesa de pessoal
        if despesa.tipo_despesa == "despesa_pessoal":
            context["funcionarios_vinculados"] = (
                DespesaFuncionario.objects.filter(
                    despesa=despesa,
                ).select_related("funcionario")
            )

        return context

    def get(self, request, *args, **kwargs):
        despesa = self.get_object()
        if despesa.tipo_despesa == "despesa_pessoal":
            return redirect("financeiro:despesa_pessoal_detail", despesa.pk)
        return super().get(request, *args, **kwargs)


class FornecedorDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Fornecedor
    template_name = "financeiro/fornecedor_detail.html"
    context_object_name = "fornecedor"
    permission_required = ("financeiro.view_fornecedor",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["contratos"] = Contrato.objects.filter(fornecedor=self.object)
        context["empenhos"] = Empenho.objects.filter(
            despesa__fornecedor=self.object,
        )
        return context


class ContaBancariaDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = ContaBancaria
    template_name = "financeiro/conta_bancaria_detail.html"
    context_object_name = "conta"
    permission_required = ("financeiro.view_contabancaria",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get filter parameters from request
        descricao = self.request.GET.get('descricao', '').strip()
        tipo = self.request.GET.get('tipo', '').strip()
        
        # Start with base queryset
        transacoes = TransacaoFinanceira.objects.filter(
            conta_bancaria=self.object,
        )
        
        # Apply filters if provided
        if descricao:
            transacoes = transacoes.filter(descricao__icontains=descricao)
            
        if tipo:
            transacoes = transacoes.filter(tipo__icontains=tipo)
        
        # Order by date (newest first)
        transacoes = transacoes.order_by("-data_transacao")
        
        # Add to context
        context["transacoes"] = transacoes
        
        # Add filter values to context for template
        context["filter_descricao"] = descricao
        context["filter_tipo"] = tipo
        
        # Calculate totals for the filtered results
        total_entradas = transacoes.filter(tipo='entrada').aggregate(Sum('valor'))['valor__sum'] or 0
        total_saidas = transacoes.filter(tipo='saida').aggregate(Sum('valor'))['valor__sum'] or 0
        saldo_atual = total_entradas - total_saidas
        
        context["total_entradas"] = total_entradas
        context["total_saidas"] = total_saidas
        context["saldo_atual"] = saldo_atual
        
        # Calculate transactions by source (fonte_receita)
        transacoes_por_fonte = {}
        for transacao in transacoes.filter(fonte_receita__isnull=False):
            fonte_nome = str(transacao.fonte_receita)
            if fonte_nome not in transacoes_por_fonte:
                transacoes_por_fonte[fonte_nome] = {
                    'entrada': 0,
                    'saida': 0,
                    'saldo': 0
                }
            
            if transacao.tipo == 'entrada':
                transacoes_por_fonte[fonte_nome]['entrada'] += transacao.valor
                transacoes_por_fonte[fonte_nome]['saldo'] += transacao.valor
            else:
                transacoes_por_fonte[fonte_nome]['saida'] += transacao.valor
                transacoes_por_fonte[fonte_nome]['saldo'] -= transacao.valor
        
        context["transacoes_por_fonte"] = transacoes_por_fonte
        
        return context


class ContaBancariaUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = ContaBancaria
    form_class = ContaBancariaForm
    template_name = "financeiro/conta_bancaria_update.html"
    context_object_name = "conta"
    permission_required = ("financeiro.change_contabancaria",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def get_success_url(self):
        return reverse_lazy("financeiro:conta_bancaria_detail", kwargs={"pk": self.object.pk})


class ReceitaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Receita
    template_name = "financeiro/receitas_list.html"
    context_object_name = "receitas"
    paginate_by = 10
    permission_required = ("financeiro.view_receita",)

    def get_queryset(self):
        queryset = Receita.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por fonte
        fonte = self.request.GET.get("fonte", "")
        if fonte:
            queryset = queryset.filter(fonte__icontains=fonte)

        # Filtro por valor mínimo
        valor_min = self.request.GET.get("valor_min", "")
        if valor_min:
            try:
                valor_min = Decimal(valor_min)
                queryset = queryset.filter(valor__gte=valor_min)
            except (ValueError, TypeError):
                pass

        # Filtro por valor máximo
        valor_max = self.request.GET.get("valor_max", "")
        if valor_max:
            try:
                valor_max = Decimal(valor_max)
                queryset = queryset.filter(valor__lte=valor_max)
            except (ValueError, TypeError):
                pass

        # Filtro por data de recebimento início
        data_recebimento_inicio = self.request.GET.get("data_recebimento_inicio", "")
        if data_recebimento_inicio:
            try:
                data_inicio = datetime.strptime(data_recebimento_inicio, "%Y-%m-%d").date()
                queryset = queryset.filter(data_recebimento__gte=data_inicio)
            except (ValueError, TypeError):
                pass

        # Filtro por data de recebimento fim
        data_recebimento_fim = self.request.GET.get("data_recebimento_fim", "")
        if data_recebimento_fim:
            try:
                data_fim = datetime.strptime(data_recebimento_fim, "%Y-%m-%d").date()
                queryset = queryset.filter(data_recebimento__lte=data_fim)
            except (ValueError, TypeError):
                pass

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["receitas_pendentes"] = self.get_queryset().filter(
            status="pendente"
        )
        return context


class ReceitaDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Receita
    template_name = "financeiro/receita_detail.html"
    context_object_name = "receita"
    permission_required = ("financeiro.view_receita",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


class EmentarioDespesaUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    template_name = "financeiro/ementario_despesa_update.html"
    permission_required = ("financeiro.change_ementariodespesa",)

    def get(self, request, codigo, exercicio_pk):
        exercicio = Exercicio.objects.get(
            cliente=get_safe_user(request).cliente,
            pk=exercicio_pk,
        )
        despesa = get_object_or_404(
            EmentarioDespesa,
            cliente=get_safe_user(request).cliente,
            exercicio=exercicio,
            codigo=codigo,
        )
        return render(request, self.template_name, {"despesa": despesa})

    def post(self, request, codigo, exercicio_pk):
        exercicio = Exercicio.objects.get(
            cliente=get_safe_user(request).cliente,
            pk=exercicio_pk,
        )
        despesa = get_object_or_404(
            EmentarioDespesa,
            cliente=get_safe_user(request).cliente,
            exercicio=exercicio,
            codigo=codigo,
        )
        despesa.especificacao = request.POST.get("especificacao")
        despesa.save()
        return redirect("financeiro:despesa_ementario_create")


class EmentarioDespesaDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    permission_required = ("financeiro.delete_ementariodespesa",)

    def post(self, request, codigo, exercicio_pk):
        exercicio = Exercicio.objects.get(
            cliente=get_safe_user(request).cliente,
            pk=exercicio_pk,
        )

        def excluir_com_filhos(request, exercicio, codigo):
            despesa = get_object_or_404(
                EmentarioDespesa,
                cliente=get_safe_user(request).cliente,
                exercicio=exercicio,
                codigo=codigo,
            )
            despesas = EmentarioDespesa.objects.filter(
                cliente=get_safe_user(request).cliente,
                exercicio=exercicio,
                codigo_superior=despesa.codigo,
            )
            for d in despesas:
                excluir_com_filhos(request, exercicio, d.codigo)
            EmentarioDespesa.objects.filter(
                cliente=get_safe_user(request).cliente,
                exercicio=exercicio,
                codigo=codigo,
            ).delete()

        excluir_com_filhos(request, exercicio, codigo)
        return redirect("financeiro:despesa_ementario_create")


class EmentarioDespesaCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = EmentarioDespesa
    form_class = EmentarioDespesaForm
    template_name = "financeiro/ementario_despesa_form.html"
    success_url = reverse_lazy("financeiro:despesa_ementario_list")
    permission_required = ("financeiro.add_ementariodespesa",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Ementário de despesa cadastrado com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar ementário de despesa: {e!s}",
            )
            return self.form_invalid(form)


class EmentarioDespesaItemCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = EmentarioDespesaItem
    form_class = EmentarioDespesaItemForm
    template_name = "financeiro/ementario_despesa_item_form.html"
    permission_required = ("financeiro.add_ementariodespesaitem",)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        ementario_id = self.kwargs.get("ementario_id")
        ementario = get_object_or_404(EmentarioDespesa, pk=ementario_id)
        context["ementario"] = ementario
        return context

    def form_valid(self, form):
        try:
            ementario_id = self.kwargs.get("ementario_id")
            ementario = get_object_or_404(EmentarioDespesa, pk=ementario_id)
            form.instance.ementario = ementario
            response = super().form_valid(form)
            messages.success(self.request, "Item adicionado com sucesso")
            return response
        except Exception as e:
            messages.error(self.request, f"Erro ao adicionar item: {e!s}")
            return self.form_invalid(form)

    def get_success_url(self):
        ementario_id = self.kwargs.get("ementario_id")
        return reverse_lazy(
            "financeiro:despesa_ementario_detail",
            args=[ementario_id],
        )


class LiquidacaoCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = LiquidacaoForm
    template_name = "financeiro/liquidacao_form.html"
    permission_required = ("financeiro.add_liquidacao",)

    def dispatch(self, request, *args, **kwargs):
        self.despesa = get_object_or_404(
            Despesa,
            pk=self.kwargs.get("despesa_id"),
            cliente=get_safe_user(self.request).cliente,
        )
        self.empenho = get_object_or_404(
            Empenho,
            pk=self.kwargs.get("empenho_id"),
            cliente=get_safe_user(self.request).cliente,
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["despesa"] = self.despesa
        kwargs["empenho"] = self.empenho
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["empenho"] = self.empenho

        # Calcula o valor já liquidado
        valor_ja_liquidado = (
            Liquidacao.objects.filter(
                empenho=self.empenho,
                cliente=self.despesa.cliente,
            ).aggregate(total=Sum("valor_liquidado"))["total"]
            or 0
        )
        context["valor_ja_liquidado"] = valor_ja_liquidado
        context["valor_restante"] = (
            self.empenho.valor_empenhado - valor_ja_liquidado
        )

        anexo_formset = formset_factory(
            LiquidacaoAnexoForm,
            extra=1,
            can_delete=True,
        )
        if self.request.POST:
            context["arquivo_formset"] = anexo_formset(
                self.request.POST,
                self.request.FILES,
                prefix="arquivos",
            )
        else:
            context["arquivo_formset"] = anexo_formset(prefix="arquivos")
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        arquivo_formset = context["arquivo_formset"]

        if not arquivo_formset.is_valid():
            return self.render_to_response(self.get_context_data(form=form))

        with transaction.atomic():
            liquidacao = form.save(commit=False)
            liquidacao.save()

            for anexo_form in arquivo_formset:
                if anexo_form.cleaned_data and not anexo_form.cleaned_data.get(
                    "DELETE",
                    False,
                ):
                    arquivo = Arquivo.objects.create(
                        cliente=self.despesa.cliente,
                        arquivo=anexo_form.cleaned_data["arquivo"],
                        descricao=anexo_form.cleaned_data["descricao"],
                    )
                    LiquidacaoAnexo.objects.create(
                        cliente=self.despesa.cliente,
                        liquidacao=liquidacao,
                        arquivo=arquivo,
                        tipo=anexo_form.cleaned_data["tipo"],
                    )

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:liquidacao_detail",
            kwargs={"pk": self.object.pk},
        )


class LiquidacaoDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Liquidacao
    template_name = "financeiro/liquidacao_detail.html"
    context_object_name = "liquidacao"
    permission_required = ("financeiro.view_liquidacao",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


class FundoMunicipalListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = FundoMunicipal
    template_name = "financeiro/fundo_municipal_list.html"
    context_object_name = "fundos_municipais"
    permission_required = ("financeiro.view_fundomunicipal",)
    paginate_by = 10

    def get_queryset(self):
        queryset = FundoMunicipal.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por nome
        nome = self.request.GET.get("nome", "")
        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        # Filtro por descrição
        descricao = self.request.GET.get("descricao", "")
        if descricao:
            queryset = queryset.filter(descricao__icontains=descricao)

        return queryset


class FundoMunicipalCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = FundoMunicipalForm
    template_name = "financeiro/fundo_municipal_form.html"
    success_url = reverse_lazy("financeiro:fundo_municipal_list")
    permission_required = ("financeiro.add_fundomunicipal",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Fundo municipal cadastrado com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar fundo municipal: {e!s}",
            )
            return self.form_invalid(form)


class FundoMunicipalDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = FundoMunicipal
    template_name = "financeiro/fundo_municipal_detail.html"
    context_object_name = "fundo_municipal"
    permission_required = ("financeiro.view_fundomunicipal",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get all contas bancarias related to this fundo municipal
        contas_bancarias = ContaBancaria.objects.filter(
            cliente=self.request.cliente,
            fundo_municipal=self.object,
        )

        # Calculate total receitas from all related contas bancarias
        total_receitas = (
            TransacaoFinanceira.objects.filter(
                cliente=self.request.cliente,
                conta_bancaria__in=contas_bancarias,
                tipo="entrada",
                status="realizado",
            ).aggregate(total=Sum("valor"))["total"]
            or 0
        )

        context["total_receitas"] = total_receitas
        return context


class EmpenhoLiquidacaoListView(LoginRequiredMixin, View):
    """Exibe os empenhos e liquidações pendentes de pagamento,
    agrupando os valores totais."""

    template_name = "financeiro/empenho_liquidacao_list.html"

    def get_queryset(self, cliente):
        empenhados = Empenho.objects.filter(
            cliente=cliente,
            despesa__status="empenhada",
        )
        liquidados = Liquidacao.objects.filter(
            cliente=cliente,
            despesa__status="liquidada",
        )

        return {
            "empenhados": empenhados,
            "liquidados": liquidados,
        }

    def get(self, request, *args, **kwargs):
        cliente = get_safe_user(request).cliente

        data = self.get_queryset(cliente)
        context = {
            **data,
            "total_empenhados": data["empenhados"].aggregate(
                Sum("valor_empenhado"),
            )["valor_empenhado__sum"]
            or 0,
            "total_liquidados": data["liquidados"].aggregate(
                Sum("valor_liquidado"),
            )["valor_liquidado__sum"]
            or 0,
        }

        return render(request, self.template_name, context)


class AditivoContratoCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = AditivoContratoForm
    template_name = "financeiro/aditivo_contrato_form.html"
    permission_required = (
        "financeiro.change_contrato",
        "financeiro.add_aditivocontrato",
    )

    def dispatch(self, request, *args, **kwargs):
        self.contrato = get_object_or_404(
            Contrato,
            pk=self.kwargs.get("contrato_id"),
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["contrato"] = self.contrato
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["contrato"] = self.contrato
        return context

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, "Aditivo cadastrado com sucesso")
            return response
        except Exception as e:
            messages.error(self.request, f"Erro ao cadastrar aditivo: {e!s}")
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:contrato_detail",
            kwargs={"pk": self.contrato.pk},
        )


class ReceitaCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = ReceitaForm
    template_name = "financeiro/receita_form.html"
    permission_required = ("financeiro.add_receita",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        anexo_formset = formset_factory(
            ReceitaAnexoForm,
            extra=1,
            can_delete=True,
        )
        if self.request.POST:
            context["arquivo_formset"] = anexo_formset(
                self.request.POST,
                self.request.FILES,
                prefix="arquivos",
            )
        else:
            context["arquivo_formset"] = anexo_formset(prefix="arquivos")
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        arquivo_formset = context["arquivo_formset"]
        if arquivo_formset.is_valid():
            with transaction.atomic():
                receita = form.save()
                for arquivo_form in arquivo_formset:
                    if (
                        arquivo_form.cleaned_data
                        and not arquivo_form.cleaned_data.get(
                            "DELETE",
                            False,
                        )
                    ):
                        arquivo_file = arquivo_form.cleaned_data.get("arquivo")
                        descricao = arquivo_form.cleaned_data.get("descricao")
                        tipo = arquivo_form.cleaned_data.get("tipo")

                        arquivo_obj = Arquivo(
                            cliente=receita.cliente,
                            arquivo=arquivo_file,
                            descricao=descricao,
                        )
                        arquivo_obj.save()

                        anexo = ReceitaAnexo(
                            cliente=receita.cliente,
                            receita=receita,
                            arquivo=arquivo_obj,
                            tipo=tipo,
                        )
                        anexo.save()
            messages.success(
                self.request,
                "Receita foi cadastrada com sucesso",
            )
            return redirect(self.get_success_url())
        return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy("financeiro:receitas_list")


class PagamentoCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = PagamentoForm
    template_name = "financeiro/pagamento_form.html"
    permission_required = ("financeiro.add_pagamento",)

    def dispatch(self, request, *args, **kwargs):
        self.liquidacao = get_object_or_404(
            Liquidacao,
            pk=kwargs["pk"],
            cliente=get_safe_user(self.request).cliente,
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        kwargs["liquidacao"] = self.liquidacao
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["liquidacao"] = self.liquidacao

        anexo_formset = formset_factory(
            PagamentoAnexoForm,
            extra=1,
            can_delete=True,
        )

        context["valor_total"] = self.liquidacao.valor_liquidado
        retido = (
            self.liquidacao.retencaofonte_set.all().aggregate(
                total=Sum("valor"),
            )["total"]
            or 0
        )
        context["valor_retido"] = retido
        context["valor_a_pagar"] = self.liquidacao.valor_liquidado - retido

        if self.request.POST:
            context["arquivo_formset"] = anexo_formset(
                self.request.POST,
                self.request.FILES,
                prefix="arquivos",
            )
        else:
            context["arquivo_formset"] = anexo_formset(prefix="arquivos")

        return context

    def form_valid(self, form):  # noqa: PLR0915, PLR0912, PLR0911, C901
        context = self.get_context_data()
        arquivo_formset = context["arquivo_formset"]
        fontes_receita_data = self.request.POST.getlist("fontes_receita")
        valores_fontes = {}

        if not arquivo_formset.is_valid():
            return self.form_invalid(form)

        for fonte_id in fontes_receita_data:
            valor = self.request.POST.get(f"valor_fonte_{fonte_id}")
            if valor:
                tratado = Decimal(valor.replace(".", "").replace(",", "."))
                valores_fontes[fonte_id] = tratado

        if not valores_fontes:
            messages.error(
                self.request,
                "Fontes para pagamento devem ser informadas",
            )
            return self.form_invalid(form)

        conta_bancaria = form.cleaned_data["conta_bancaria"]
        valor_pago = self.liquidacao.valor_liquidado

        # Verifica se conta bancária tem saldo suficiente na conta
        if valor_pago > conta_bancaria.saldo_atual:
            messages.error(
                self.request,
                "Saldo insuficiente na conta bancária",
            )
            return self.form_invalid(form)

        for fonte_id, valor in valores_fontes.items():
            if valor <= 0:
                messages.error(
                    self.request,
                    (
                        "O valor informado para a fonte "
                        f"{fonte_id} deve ser maior que zero"
                    ),
                )
                return self.form_invalid(form)

        ## Verificação de saldo em fontes de receita
        total_pagamento = sum(valores_fontes.values())
        if total_pagamento != valor_pago:
            messages.error(
                self.request,
                "Os valores informados devem ser iguais ao valor a ser pago",
            )
            return self.form_invalid(form)

        fontes = FonteReceita.objects.filter(
            id__in=valores_fontes.keys(),
        )

        if not fontes:
            messages.error(
                self.request,
                "Fontes informadas indisponíveis",
            )
            return self.form_invalid(form)

        # Verifica se cada fonte tem saldo suficiente
        for pk, valor in valores_fontes.items():
            fonte = FonteReceita.objects.get(pk=pk)
            if valor > fonte.saldo:
                messages.error(
                    self.request,
                    f"Saldo insuficiente para a fonte {fonte.nome}",
                )
                return self.form_invalid(form)

        # Checar se data de pagamento é futura
        tz = pytz.timezone("America/Sao_Paulo")
        now = datetime.now(tz).date()
        data_pagamento = form.cleaned_data.get("data_pagamento")
        if data_pagamento and data_pagamento > now:
            messages.error(
                self.request,
                "A data de pagamento não pode ser futura",
            )
            return self.form_invalid(form)

        with transaction.atomic():
            # Preparar dados
            pagamento = form.save(commit=False)
            pagamento.valor_pago = valor_pago

            retido = (
                self.liquidacao.retencaofonte_set.all().aggregate(
                    total=Sum("valor"),
                )["total"]
                or 0
            )
            pagamento.valor_retido = retido

            # Aplicar transações
            pagamento.save()

            # Anexos
            for arquivo_form in arquivo_formset:
                if (
                    arquivo_form.cleaned_data
                    and not arquivo_form.cleaned_data.get("DELETE", False)
                ):
                    arquivo_file = arquivo_form.cleaned_data.get("arquivo")
                    descricao = arquivo_form.cleaned_data.get("descricao")
                    tipo = arquivo_form.cleaned_data.get("tipo")

                    arquivo_obj = Arquivo(
                        cliente=pagamento.cliente,
                        arquivo=arquivo_file,
                        descricao=descricao,
                    )
                    arquivo_obj.save()

                    PagamentoAnexo.objects.create(
                        cliente=pagamento.cliente,
                        pagamento=pagamento,
                        arquivo=arquivo_obj,
                        tipo=tipo,
                    )

            # Fontes de receita: criar transações
            for fonte_id, valor in valores_fontes.items():
                fonte = FonteReceita.objects.select_for_update().get(
                    pk=fonte_id,
                )

                transacao = TransacaoFinanceira.objects.create(
                    cliente=pagamento.cliente,
                    tipo="saida",
                    descricao=f"Pagamento usando a fonte {fonte.nome}",
                    exercicio=form.cleaned_data["exercicio"],
                    conta_bancaria=conta_bancaria,
                    valor=valor,
                    data_transacao=data_pagamento,
                    fonte=fonte,
                    status="realizado",
                )
                pagamento.transacoes.add(transacao)

            # Retenções
            for retencao in self.liquidacao.retencaofonte_set.all():
                conta_destino = retencao.tipo.conta_bancaria_destino
                fonte_destino = retencao.tipo.fonte_receita_destino

                transacao = TransacaoFinanceira.objects.create(
                    cliente=self.liquidacao.cliente,
                    exercicio=form.cleaned_data["exercicio"],
                    tipo="entrada",
                    descricao=f"Retenção de fonte {retencao.tipo.nome}",
                    conta_bancaria=conta_destino,
                    valor=retencao.valor,
                    data_transacao=data_pagamento,
                    fonte=fonte_destino,
                    status="realizado",
                )
                RetencaoFonteTransacaoFinanceira.objects.create(
                    cliente=self.liquidacao.cliente,
                    retencao=retencao,
                    transacao=transacao,
                )
                # Update retencao status to "pago"
                retencao.status = "pago"
                retencao.save()

            # Atualização do status da despesa
            total_pagamentos = (
                Pagamento.objects.filter(
                    despesa=self.liquidacao.despesa,
                    cliente=self.liquidacao.cliente,
                ).aggregate(total=Sum("valor_pago"))["total"]
                or 0
            )

            if total_pagamentos == self.liquidacao.despesa.valor_total:
                self.liquidacao.despesa.status = Despesa.Status.PAGA
                self.liquidacao.despesa.save()

            if self.liquidacao.despesa.contrato:
                contrato = self.liquidacao.despesa.contrato
                contrato.total_pago += valor_pago
                contrato.save()

                if contrato.total_pago >= contrato.valor_total:
                    contrato.status = Contrato.Status.PAGO
                    contrato.save()

            messages.success(
                self.request,
                "Pagamento foi cadastrado com sucesso",
            )
            return redirect(
                "financeiro:liquidacao_detail",
                pk=self.liquidacao.pk,
            )


class FonteReceitaDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = FonteReceita
    template_name = "financeiro/fonte_receita_detail.html"
    context_object_name = "fonte_receita"
    permission_required = ("financeiro.view_fontereceita",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


class FonteReceitaUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = FonteReceita
    form_class = FonteReceitaForm
    template_name = "financeiro/fonte_receita_update.html"
    context_object_name = "fonte_receita"
    permission_required = ("financeiro.change_fontereceita",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def get_success_url(self):
        return reverse_lazy("financeiro:fonte_receita_detail", kwargs={"pk": self.object.pk})


class FonteReceitaAutocompleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    AutocompleteView,
):
    model = FonteReceita
    query_by = ["nome"]
    permission_required = ("financeiro.view_fontereceita",)


class ContaBancariaFonteReceitaView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    TemplateView,
):
    template_name = "financeiro/conta_bancaria_fonte_receita.html"
    permission_required = (
        "financeiro.change_contabancaria",
        "financeiro.change_fontereceita",
    )

    def get_object(self):
        return get_object_or_404(
            ContaBancaria,
            cliente=get_safe_user(self.request).cliente,
            pk=self.kwargs["pk"],
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        conta = self.get_object()
        context["conta"] = conta

        contabancariafontereceitaformset = formset_factory(
            ContaBancariaFonteReceitaForm,
            extra=1,
            can_delete=True,
        )

        if self.request.method == "POST":
            formset = contabancariafontereceitaformset(
                self.request.POST,
                form_kwargs={"cliente": self.request.cliente},
            )
            context["formset"] = formset
        else:
            # Busca as relações existentes com seus saldos
            relacoes = ContaBancariaFonteReceita.objects.filter(
                conta_bancaria=conta,
            ).select_related("fonte_receita")

            initial_data = [
                {
                    "fonte_receita": rel.fonte_receita.pk,
                    "saldo": rel.saldo,
                }
                for rel in relacoes
            ]
            formset = contabancariafontereceitaformset(
                initial=initial_data,
                form_kwargs={"cliente": self.request.cliente},
            )
            context["formset"] = formset

        return context

    def post(self, request, *args, **kwargs):  # noqa: C901
        context = self.get_context_data()
        formset = context["formset"]

        if formset.is_valid():
            fontes = []
            conta = self.get_object()

            # Verifica se alguma relação que está sendo excluída tem saldo
            for form in formset:
                if form.cleaned_data and form.cleaned_data.get(
                    "DELETE",
                    False,
                ):
                    fonte = form.cleaned_data.get("fonte_receita")
                    if fonte.tipos_retencao_fonte.filter(
                        conta_bancaria_destino=conta,
                        status="ativo",
                    ).exists():
                        form.add_error(
                            "fonte_receita",
                            (
                                "Não é possível excluir esta fonte de "
                                "receita pois possui tipo de retenção "
                                "na fonte ativa para essa conta"
                            ),
                        )
                    relacao = ContaBancariaFonteReceita.objects.filter(
                        conta_bancaria=conta,
                        fonte_receita=fonte,
                    ).first()
                    if relacao and relacao.saldo > 0:
                        form.add_error(
                            "fonte_receita",
                            (
                                "Não é possível excluir esta fonte de "
                                "receita pois ainda possui saldo de R$"
                                f"{relacao.saldo:.2f}"
                            ),
                        )
                    if not form.is_valid():
                        return self.render_to_response(context)

            # Se chegou aqui, pode prosseguir com as alterações
            for form in formset:
                if form.cleaned_data and not form.cleaned_data.get(
                    "DELETE",
                    False,
                ):
                    fonte = form.cleaned_data["fonte_receita"]

                    if fonte in fontes:
                        form.add_error(
                            "fonte_receita",
                            (
                                "Esta fonte de receita já "
                                "foi selecionada em outro campo"
                            ),
                        )
                        return self.render_to_response(context)

                    fontes.append(fonte)

            # Remove vínculos antigos que não estão mais na lista
            ContaBancariaFonteReceita.objects.filter(
                conta_bancaria=conta,
            ).exclude(
                fonte_receita__in=fontes,
            ).delete()

            # Cria novos vínculos
            for fonte in fontes:
                ContaBancariaFonteReceita.objects.get_or_create(
                    conta_bancaria=conta,
                    fonte_receita=fonte,
                )

            messages.success(
                request,
                "Fontes de receita atualizadas com sucesso!",
            )
            return redirect("financeiro:conta_bancaria_detail", pk=conta.pk)

        return self.render_to_response(context)


@login_required
@permission_required(
    ("financeiro.change_contabancaria", "financeiro.change_fundomunicipal"),
)
def vincular_fundo_municipal_a_conta_bancaria(request, pk):
    conta = get_object_or_404(ContaBancaria, cliente=request.cliente, pk=pk)

    if conta.fundo_municipal:
        return redirect("financeiro:conta_bancaria_detail", pk=pk)

    cliente = get_safe_user(request).cliente

    if request.method == "POST":
        form = ContaBancariaVinculoFundoMunicipalForm(
            request.POST,
            cliente=cliente,
        )
        if form.is_valid():
            conta.fundo_municipal = form.cleaned_data.get("fundo_municipal")
            conta.save()
            messages.success(
                request,
                "Fundo municipal vinculado com sucesso",
            )
            return redirect("financeiro:conta_bancaria_detail", pk=pk)
        messages.error(
            request,
            "Erro ao vincular fundo municipal. Verifique os dados",
        )
    else:
        form = ContaBancariaVinculoFundoMunicipalForm(cliente=cliente)

    return render(
        request,
        "financeiro/conta_bancaria_vincular_fundo_municipal.html",
        {"conta": conta, "form": form},
    )


class FundoMunicipalAutocompleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    AutocompleteView,
):
    model = FundoMunicipal
    query_by = ["nome"]
    permission_required = ("financeiro.view_fundomunicipal",)


class DashboardFinanceiroView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    TemplateView,
):
    """Dashboard unificado de pendências e índices de investimento."""

    template_name = "financeiro/dashboard_financeiro.html"
    permission_required = (
        "financeiro.view_despesa",
        "financeiro.view_empenho",
        "financeiro.view_liquidacao",
        "financeiro.view_pagamento",
        "financeiro.view_receita",
        "financeiro.view_exercicio",
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cliente = get_safe_user(self.request).cliente

        # Get all exercicios for the dropdown
        context["exercicios"] = Exercicio.objects.filter(
            cliente=cliente,
        ).order_by("-ano")

        # Get exercicio
        exercicio_id = self.request.GET.get("exercicio")
        if exercicio_id:
            try:
                exercicio = Exercicio.objects.get(
                    cliente=cliente,
                    pk=exercicio_id,
                )
            except Exercicio.DoesNotExist:
                exercicio = None
        else:
            exercicio = context["exercicios"].first()

        if not exercicio:
            context["exercicio_error"] = "Exercício não encontrado."
            return context

        context["exercicio"] = exercicio
        ano = exercicio.ano

        # --- Pendências ---
        empenhados = Empenho.objects.filter(
            cliente=cliente,
            despesa__status="empenhada",
            despesa__exercicio__ano=ano,
        )
        liquidados = Liquidacao.objects.filter(
            cliente=cliente,
            despesa__status="liquidada",
            despesa__exercicio__ano=ano,
        )

        total_empenhados = (
            empenhados.aggregate(
                Sum("valor_empenhado"),
            )["valor_empenhado__sum"]
            or 0
        )
        total_liquidados = (
            liquidados.aggregate(
                Sum("valor_liquidado"),
            )["valor_liquidado__sum"]
            or 0
        )

        # Calculate total paid
        total_pagos = (
            Pagamento.objects.filter(
                cliente=cliente,
                despesa__exercicio__ano=ano,
            ).aggregate(
                Sum("valor_pago"),
            )["valor_pago__sum"]
            or 0
        )

        context["empenhados"] = empenhados
        context["liquidados"] = liquidados
        context["total_empenhados"] = total_empenhados
        context["total_liquidados"] = total_liquidados
        context["total_pagos"] = total_pagos

        # --- Índices de Investimento ---
        if cliente.tipo != "consorcio":
            total_receita = (
                TransacaoFinanceira.objects.filter(
                    cliente=cliente,
                    exercicio__ano=ano,
                    tipo="entrada",
                    status="realizado",
                ).aggregate(total=Sum("valor"))["total"]
                or 0
            )
            context["total_receita"] = total_receita

            indices = IndiceMinimoInvestimentoReceita.objects.filter(
                cliente=cliente,
                exercicio__ano=ano,
            ).select_related("fundo")

            indices_info = []
            for indice in indices:
                investido = (
                    Liquidacao.objects.filter(
                        cliente=cliente,
                        exercicio__ano=ano,
                        tomador=indice.fundo,
                        e_investimento=True,
                    ).aggregate(total=Sum("valor_liquidado"))["total"]
                    or 0
                )
                percentage = (
                    (investido / total_receita) * 100
                    if total_receita > 0
                    else 0
                )
                indices_info.append(
                    {
                        "fundo_municipal": indice.fundo,
                        "percentual_minimo": indice.percentual,
                        "total_investido": investido,
                        "percentage": percentage,
                        "atendido": percentage >= float(indice.percentual),
                    },
                )

            context["indices"] = indices_info

        return context


class FundoMunicipalUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = FundoMunicipal
    form_class = FundoMunicipalUpdateForm
    template_name = "financeiro/fundo_municipal_update.html"
    context_object_name = "fundo_municipal"
    permission_required = ("financeiro.change_fundomunicipal",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.nome.upper() in ["SAÚDE", "EDUCAÇÃO"]:
            messages.error(
                request,
                f'O Fundo Municipal "{self.object.nome}" não pode ser editado',
            )
            return redirect(
                reverse(
                    "financeiro:fundo_municipal_detail",
                    kwargs={"pk": self.object.pk},
                ),
            )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(
            self.request,
            "Fundo Municipal atualizado com sucesso",
        )
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:fundo_municipal_detail",
            args=[self.object.pk],
        )


class FornecedorUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = Fornecedor
    form_class = FornecedorUpdateForm
    template_name = "financeiro/fornecedor_update.html"
    success_url = reverse_lazy("financeiro:fornecedores_list")
    permission_required = ("financeiro.change_fornecedor",)

    def get_queryset(self):
        return Fornecedor.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["fornecedor"] = self.object
        return context


class FornecedorContratosApiView(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        contratos = Contrato.objects.filter(
            cliente=get_safe_user(request).cliente,
            fornecedor_id=pk,
        )

        if not contratos.exists():
            return JsonResponse(
                {"error": "Nenhum contrato encontrado para este fornecedor"},
                status=404,
            )

        data = [
            {
                "id": contrato.pk,
                "descricao": str(contrato),
                "valor_total": str(
                    contrato.valor_total,
                ),
            }
            for contrato in contratos
        ]
        return JsonResponse(data, safe=False)


class ContratoDetailApiView(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        contrato = Contrato.objects.filter(
            cliente=get_safe_user(request).cliente,
            pk=pk,
        ).first()

        if not contrato:
            return JsonResponse(
                {"error": "Contrato não encontrado"},
                status=404,
            )

        data = {
            "id": contrato.pk,
            "descricao": str(contrato),
            "valor_total": str(
                contrato.valor_total,
            ),
        }
        return JsonResponse(data)


class TipoRetencaoFonteListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = TipoRetencaoFonte
    template_name = "financeiro/tipo_retencao_fonte_list.html"
    context_object_name = "tipos"
    permission_required = "financeiro.view_tiporetencaofonte"
    paginate_by = 10

    def get_queryset(self):
        queryset = TipoRetencaoFonte.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por nome
        nome = self.request.GET.get("nome", "")
        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        # Filtro por percentual mínimo
        percentual_min = self.request.GET.get("percentual_min", "")
        if percentual_min:
            try:
                percentual_min = Decimal(percentual_min)
                queryset = queryset.filter(percentual__gte=percentual_min)
            except (ValueError, TypeError):
                pass

        # Filtro por percentual máximo
        percentual_max = self.request.GET.get("percentual_max", "")
        if percentual_max:
            try:
                percentual_max = Decimal(percentual_max)
                queryset = queryset.filter(percentual__lte=percentual_max)
            except (ValueError, TypeError):
                pass

        # Filtro por esfera
        esfera = self.request.GET.get("esfera", "")
        if esfera:
            queryset = queryset.filter(esfera=esfera)

        # Filtro por conta de destino
        conta_destino = self.request.GET.get("conta_destino", "")
        if conta_destino:
            queryset = queryset.filter(conta_destino__icontains=conta_destino)

        return queryset


class TipoRetencaoFonteDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = TipoRetencaoFonte
    template_name = "financeiro/tipo_retencao_fonte_detail.html"
    context_object_name = "tipo"
    permission_required = "financeiro.view_tiporetencaofonte"

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


class TipoRetencaoFonteCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = TipoRetencaoFonte
    form_class = TipoRetencaoFonteForm
    template_name = "financeiro/tipo_retencao_fonte_form.html"
    success_url = reverse_lazy("financeiro:tipo_retencao_fonte_list")
    permission_required = "financeiro.add_tiporetencaofonte"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Tipo de retenção cadastrado com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar tipo de retenção: {e!s}",
            )
            return self.form_invalid(form)


class TipoRetencaoFonteUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = TipoRetencaoFonte
    form_class = TipoRetencaoFonteUpdateForm
    template_name = "financeiro/tipo_retencao_fonte_update.html"
    context_object_name = "tipo"
    permission_required = ("financeiro.change_tiporetencaofonte",)

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_success_url(self) -> str:
        return reverse_lazy(
            "financeiro:tipo_retencao_fonte_detail",
            kwargs={"pk": self.kwargs.get("pk")},
        )


class TipoRetencaoFontePercentualApiView(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        try:
            tipo = TipoRetencaoFonte.objects.get(
                cliente=get_safe_user(request).cliente,
                pk=pk,
            )
            return JsonResponse(
                {
                    "percentual": str(tipo.percentual)
                    if tipo.percentual
                    else None,
                },
            )
        except TipoRetencaoFonte.DoesNotExist:
            return JsonResponse(
                {"error": "Tipo de retenção não encontrado"},
                status=404,
            )


class FundoMunicipalReceitasView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = Receita
    template_name = "financeiro/fundo_municipal_receitas.html"
    context_object_name = "receitas"
    permission_required = (
        "financeiro.view_fundomunicipal",
        "financeiro.view_receita",
    )
    paginate_by = 10

    def get_queryset(self):
        fundo_municipal = get_object_or_404(
            FundoMunicipal,
            pk=self.kwargs["pk"],
            cliente=get_safe_user(self.request).cliente,
        )

        # Get all contas bancarias related to this fundo municipal
        contas_bancarias = ContaBancaria.objects.filter(
            cliente=self.request.cliente,
            fundo_municipal=fundo_municipal,
        )

        # Get all receitas from these contas bancarias
        queryset = (
            Receita.objects.filter(
                cliente=self.request.cliente,
                transacao__conta_bancaria__in=contas_bancarias,
            )
            .select_related("transacao__conta_bancaria")
        )

        # Filtrando por descrição
        descricao = self.request.GET.get("descricao", "")
        if descricao:
            queryset = queryset.filter(descricao__icontains=descricao)

        # Filtrando por fonte receita
        fonte_receita = self.request.GET.get("fonte_receita", "")
        if fonte_receita:
            queryset = queryset.filter(fonte_receita__nome__icontains=fonte_receita)

        return queryset.order_by("-criado_em")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        fundo_municipal = get_object_or_404(
            FundoMunicipal,
            pk=self.kwargs["pk"],
            cliente=self.request.cliente,
        )
        context["fundo_municipal"] = fundo_municipal
        return context


class EmentarioDespesaItemDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = EmentarioDespesaItem
    template_name = "financeiro/ementario_despesa_item_detail.html"
    context_object_name = "item"
    permission_required = (
        "financeiro.view_ementariodespesa",
        "financeiro.view_ementariodespesaitem",
    )

    def get_queryset(self):
        return EmentarioDespesaItem.objects.filter(
            ementario__cliente=get_safe_user(self.request).cliente,
        )


class IndiceMinimoInvestimentoDespesaCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = IndiceMinimoInvestimentoDespesaForm
    template_name = "financeiro/indiceminimoinvestimentodespesa_form.html"
    permission_required = (
        "financeiro.view_ementariodespesaitem",
        "financeiro.add_indiceminimoinvestimentodespesa",
    )

    def get_success_url(self) -> str:
        return reverse(
            "financeiro:ementario_despesa_item_detail",
            kwargs={"pk": self.kwargs["pk"]},
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["item"] = get_object_or_404(
            EmentarioDespesaItem,
            pk=self.kwargs["pk"],
        )
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        item = get_object_or_404(EmentarioDespesaItem, pk=self.kwargs["pk"])
        kwargs["item_despesa"] = item
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Índice mínimo de investimento cadastrado com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar índice mínimo de investimento: {e!s}",
            )
            return self.form_invalid(form)


class RetencaoFonteCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = RetencaoFonteCreateForm
    template_name = "financeiro/retencao_fonte_form.html"
    permission_required = "financeiro.add_retencaofonte"

    def dispatch(self, request, *args, **kwargs):
        self.liquidacao = get_object_or_404(
            Liquidacao,
            pk=self.kwargs["pk"],
            cliente=get_safe_user(self.request).cliente,
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["liquidacao"] = self.liquidacao
        return kwargs

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["liquidacao"] = self.liquidacao
        return context

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Retenção de fonte cadastrada com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar retenção de fonte: {e!s}",
            )
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:liquidacao_detail",
            kwargs={
                "pk": self.liquidacao.pk,
            },
        )


class TransacaoFinanceiraListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = TransacaoFinanceira
    template_name = "financeiro/transacao_financeira_list.html"
    context_object_name = "transacoes"
    permission_required = ("financeiro.view_transacaofinanceira",)
    paginate_by = 10

    def get_queryset(self):
        self.conta_bancaria = get_object_or_404(
            ContaBancaria,
            pk=self.kwargs["conta_pk"],
            cliente=get_safe_user(self.request).cliente,
        )
        
        queryset = TransacaoFinanceira.objects.filter(
            cliente=get_safe_user(self.request).cliente,
            conta_bancaria=self.conta_bancaria,
        ).select_related('fonte')

        # Filtrando por descrição
        descricao = self.request.GET.get("descricao", "")
        if descricao:
            queryset = queryset.filter(descricao__icontains=descricao)

        # Filtrando por tipo
        tipo = self.request.GET.get("tipo", "")
        if tipo:
            queryset = queryset.filter(tipo=tipo)

        return queryset

    def get_context_data(self, **kwargs):
        from decimal import Decimal
        context = super().get_context_data(**kwargs)
        transacoes = self.get_queryset()
        
        # Cálculo dos totais
        total_entradas = transacoes.filter(tipo='entrada').aggregate(
            total=Sum('valor')
        )['total'] or Decimal('0.00')
        
        total_saidas = transacoes.filter(tipo='saida').aggregate(
            total=Sum('valor')
        )['total'] or Decimal('0.00')
        
        # Garantindo que temos valores decimais
        if not isinstance(total_entradas, Decimal):
            total_entradas = Decimal(str(total_entradas or '0.00'))
        if not isinstance(total_saidas, Decimal):
            total_saidas = Decimal(str(total_saidas or '0.00'))
            
        saldo_atual = total_entradas - total_saidas
        
        # Cálculo por fonte de receita
        transacoes_por_fonte = {}
        for transacao in transacoes.filter(fonte__isnull=False):
            fonte_nome = str(transacao.fonte) if transacao.fonte else 'Sem Fonte'
            if fonte_nome not in transacoes_por_fonte:
                transacoes_por_fonte[fonte_nome] = {
                    'entrada': Decimal('0.00'),
                    'saida': Decimal('0.00'),
                    'saldo': Decimal('0.00')
                }
            
            valor = Decimal(str(transacao.valor))  # Garantindo que é Decimal
            if transacao.tipo == 'entrada':
                transacoes_por_fonte[fonte_nome]['entrada'] += valor
                transacoes_por_fonte[fonte_nome]['saldo'] += valor
            else:
                transacoes_por_fonte[fonte_nome]['saida'] += valor
                transacoes_por_fonte[fonte_nome]['saldo'] -= valor
        
        # Adicionando ao contexto com valores formatados
        context.update({
            'total_entradas': total_entradas.quantize(Decimal('0.01')),
            'total_saidas': total_saidas.quantize(Decimal('0.01')),
            'saldo_atual': saldo_atual.quantize(Decimal('0.01')),
            'transacoes_por_fonte': transacoes_por_fonte,
            'conta_bancaria': self.conta_bancaria,
            'transacoes_pendentes': transacoes.filter(status='pendente')
        })
        
        return context


class TransacaoFinanceiraDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = TransacaoFinanceira
    template_name = "financeiro/transacao_financeira_detail.html"
    context_object_name = "transacao"
    permission_required = ("financeiro.view_transacaofinanceira",)

    def get_queryset(self):
        return TransacaoFinanceira.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


def fontes_por_conta_bancaria(request):
    conta_id = request.GET.get("conta_id")
    fontes = []
    if conta_id:
        try:
            conta = ContaBancaria.objects.get(pk=conta_id)
            relacoes = ContaBancariaFonteReceita.objects.filter(
                conta_bancaria=conta,
            ).select_related("fonte_receita")
            fontes = [
                {
                    "id": rel.fonte_receita.pk,
                    "nome": str(rel.fonte_receita),
                    "saldo": rel.saldo,
                }
                for rel in relacoes
            ]
        except ContaBancaria.DoesNotExist:
            pass
    return JsonResponse(list(fontes), safe=False)


class RetencaoFonteDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    model = RetencaoFonte
    template_name = "financeiro/retencao_fonte_confirm_delete.html"
    permission_required = "financeiro.delete_retencaofonte"

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_success_url(self):
        return reverse_lazy(
            "financeiro:liquidacao_detail",
            kwargs={"pk": self.object.liquidacao.pk},
        )


class FuncionarioListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = Funcionario
    template_name = "financeiro/funcionarios_list.html"
    context_object_name = "funcionarios"
    permission_required = ("comum.view_funcionario",)
    paginate_by = 10

    def get_queryset(self):
        queryset = Funcionario.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

        # Filtro por nome
        nome = self.request.GET.get("nome", "")
        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        # Filtro por CPF
        cpf = self.request.GET.get("cpf", "")
        if cpf:
            queryset = queryset.filter(cpf__icontains=cpf)

        # Filtro por matrícula
        matricula = self.request.GET.get("matricula", "")
        if matricula:
            queryset = queryset.filter(matricula__icontains=matricula)

        # Filtro por cargo
        cargo = self.request.GET.get("cargo", "")
        if cargo:
            queryset = queryset.filter(cargo__icontains=cargo)

        # Filtro por status
        status = self.request.GET.get("status", "")
        if status:
            queryset = queryset.filter(status=status)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["FUNCIONARIO_STATUS_CHOICES"] = FUNCIONARIO_STATUS_CHOICES
        return context


class FuncionarioCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    form_class = FuncionarioForm
    template_name = "financeiro/funcionarios_form.html"
    success_url = reverse_lazy("financeiro:funcionarios_list")
    permission_required = ("comum.add_funcionario",)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                "Funcionário cadastrado com sucesso",
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                f"Erro ao cadastrar funcionário: {e!s}",
            )
            return self.form_invalid(form)


class FuncionarioDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Funcionario
    template_name = "financeiro/funcionario_detail.html"
    context_object_name = "funcionario"
    permission_required = ("comum.view_funcionario",)

    def get_queryset(self):
        return Funcionario.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        funcionario = self.get_object()

        # Adicionar despesas vinculadas a este funcionário
        context["despesas_vinculadas"] = DespesaFuncionario.objects.filter(
            funcionario=funcionario,
        ).select_related("despesa")

        return context


class DespesaPessoalDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    permission_required = ("financeiro.change_despesa",)
    template_name = "financeiro/despesa_pessoal_detail.html"

    def get(self, request, pk):
        despesa = get_object_or_404(
            Despesa,
            pk=pk,
            tipo_despesa="despesa_pessoal",
        )
        formset_cls = modelformset_factory(
            DespesaFuncionario,
            fields=["valor_vinculado"],
            extra=0,
            can_delete=False,
        )
        formset = formset_cls(
            queryset=DespesaFuncionario.objects.filter(
                despesa=despesa,
            ).select_related("funcionario"),
        )
        return render(
            request,
            self.template_name,
            {
                "despesa": despesa,
                "formset": formset,
            },
        )

    def post(self, request, pk):
        despesa = get_object_or_404(
            Despesa,
            pk=pk,
            tipo_despesa="despesa_pessoal",
        )
        formset_cls = modelformset_factory(
            DespesaFuncionario,
            fields=["valor_vinculado"],
            extra=0,
            can_delete=False,
        )
        formset = formset_cls(
            request.POST,
            queryset=DespesaFuncionario.objects.filter(
                despesa=despesa,
            ).select_related("funcionario"),
        )
        if formset.is_valid():
            try:
                with transaction.atomic():
                    formset.save()
                    total = sum(
                        [f.instance.valor_vinculado for f in formset.forms],
                    )
                    despesa.valor_total = total
                    despesa.save()
                messages.success(
                    request,
                    "Valores dos funcionários atualizados com sucesso.",
                )
                return redirect(
                    reverse(
                        "financeiro:despesa_pessoal_detail",
                        args=[despesa.pk],
                    ),
                )
            except Exception as e:
                messages.error(request, f"Erro ao atualizar valores: {e}")
        else:
            # Explica os erros do formset
            error_msgs = []
            for i, form in enumerate(formset.forms):
                if form.errors:
                    error_msgs.append(
                        f"Funcionário {i + 1}: {form.errors.as_text()}",
                    )
            if error_msgs:
                messages.error(
                    request,
                    "Erros ao salvar os valores:<br>"
                    + "<br>".join(error_msgs),
                )
            else:
                messages.error(
                    request,
                    "Corrija os erros no formulário antes de salvar.",
                )
        return render(
            request,
            self.template_name,
            {
                "despesa": despesa,
                "formset": formset,
            },
        )


class ConfirmarPagamentoDespesaPessoalForm(forms.Form):
    data_pagamento = forms.DateField(
        label="Data do Pagamento",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    conta_bancaria = forms.ModelChoiceField(
        queryset=ContaBancaria.objects.none(),
        label="Conta Bancária",
    )
    fonte_receita = forms.ModelChoiceField(
        queryset=FonteReceita.objects.none(),
        label="Fonte de Receita",
    )

    def __init__(self, *args, **kwargs):
        cliente = kwargs.pop("cliente")
        super().__init__(*args, **kwargs)
        self.fields["conta_bancaria"].queryset = ContaBancaria.objects.filter(
            cliente=cliente,
            status="ativo",
        )
        self.fields["fonte_receita"].queryset = FonteReceita.objects.filter(
            cliente=cliente,
        )


class ConfirmarPagamentoDespesaPessoalView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    permission_required = ("financeiro.change_despesa",)
    template_name = "financeiro/confirmar_pagamento_despesa_pessoal.html"

    def get(self, request, pk):
        despesa = get_object_or_404(
            Despesa,
            pk=pk,
            tipo_despesa="despesa_pessoal",
        )
        form = ConfirmarPagamentoDespesaPessoalForm(cliente=despesa.cliente)
        return render(
            request,
            self.template_name,
            {"despesa": despesa, "form": form},
        )

    def post(self, request, pk):
        despesa = get_object_or_404(
            Despesa,
            pk=pk,
            tipo_despesa="despesa_pessoal",
        )
        form = ConfirmarPagamentoDespesaPessoalForm(
            request.POST,
            cliente=despesa.cliente,
        )
        if form.is_valid():
            data_pagamento = form.cleaned_data["data_pagamento"]
            conta = form.cleaned_data["conta_bancaria"]
            fonte = form.cleaned_data["fonte_receita"]
            valor = despesa.valor_total
            try:
                with transaction.atomic():
                    TransacaoFinanceira.objects.create(
                        cliente=despesa.cliente,
                        exercicio=despesa.exercicio,
                        conta_bancaria=conta,
                        fonte=fonte,
                        tipo="saida",
                        descricao=f"Pagamento despesa pessoal {despesa.pk}",
                        valor=valor,
                        data_transacao=data_pagamento,
                        status="realizado",
                    )
                    despesa.status = Despesa.Status.PAGA
                    despesa.save()
                messages.success(
                    request,
                    "Pagamento confirmado e despesa marcada como paga.",
                )
                return redirect(
                    reverse("financeiro:despesas_list"),
                )
            except Exception as e:
                messages.error(request, f"Erro ao confirmar pagamento: {e}")
        return render(
            request,
            self.template_name,
            {"despesa": despesa, "form": form},
        )
