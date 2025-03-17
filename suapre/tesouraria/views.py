import pandas as pd
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.db.models import Sum
from django.forms import formset_factory
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import ListView
from django.views.generic import TemplateView
from django.views.generic import View

from suapre.comum.models import Arquivo
from suapre.comum.views import AutocompleteView

from .forms import AditivoContratoForm
from .forms import ContaBancariaForm
from .forms import ContaBancariaVinculoFonteReceitaForm
from .forms import ContaBancariaVinculoFundoMunicipalForm
from .forms import ContratoForm
from .forms import DespesaForm
from .forms import EmentarioDespesaForm
from .forms import EmentarioDespesaItemForm
from .forms import EmentarioDespesaUploadForm
from .forms import ExercicioForm
from .forms import FonteReceitaForm
from .forms import FornecedorForm
from .forms import FundoMunicipalForm
from .forms import LiquidacaoAnexoForm
from .forms import LiquidacaoForm
from .forms import PagamentoAnexoForm
from .forms import PagamentoForm
from .forms import ReceitaAnexoForm
from .forms import ReceitaForm
from .models import ContaBancaria
from .models import Contrato
from .models import Despesa
from .models import EmentarioDespesa
from .models import EmentarioDespesaItem
from .models import Empenho
from .models import Exercicio
from .models import FonteReceita
from .models import Fornecedor
from .models import FundoMunicipal
from .models import IndiceMinimoInvestimento
from .models import Liquidacao
from .models import LiquidacaoAnexo
from .models import PagamentoAnexo
from .models import Receita
from .models import ReceitaAnexo
from .models import TransacaoFinanceira
from .tasks import conciliar_receitas


class ExercicioListView(LoginRequiredMixin, ListView):
    model = Exercicio
    template_name = "tesouraria/exercicios_list.html"
    context_object_name = "exercicios"

    def get_queryset(self):
        return Exercicio.objects.filter(
            cliente=self.request.cliente,
        ).order_by("-ano")


class ExercicioCreateView(LoginRequiredMixin, CreateView):
    form_class = ExercicioForm
    template_name = "tesouraria/exercicios_form.html"
    success_url = reverse_lazy("exercicios_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        return kwargs

    def form_valid(self, form):
        form.instance.cliente = self.request.cliente
        return super().form_valid(form)


class FornecedorListView(LoginRequiredMixin, ListView):
    model = Fornecedor
    template_name = "tesouraria/fornecedores_list.html"
    context_object_name = "fornecedores"

    def get_queryset(self):
        return Fornecedor.objects.filter(
            cliente=self.request.cliente,
        ).order_by("nome")


class FornecedorCreateView(LoginRequiredMixin, CreateView):
    form_class = FornecedorForm
    template_name = "tesouraria/fornecedores_form.html"
    success_url = reverse_lazy("fornecedores_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        return kwargs

    def form_valid(self, form):
        form.instance.cliente = self.request.cliente
        return super().form_valid(form)


class ContaBancariaListView(LoginRequiredMixin, ListView):
    model = ContaBancaria
    template_name = "tesouraria/contas_bancarias_list.html"
    context_object_name = "contas_bancarias"

    def get_queryset(self):
        return ContaBancaria.objects.filter(
            cliente=self.request.cliente,
        ).order_by(
            "banco",
            "agencia",
        )


class ContaBancariaCreateView(LoginRequiredMixin, CreateView):
    form_class = ContaBancariaForm
    template_name = "tesouraria/contas_bancarias_form.html"
    success_url = reverse_lazy("contas_bancarias_list")

    def form_valid(self, form):
        form.instance.cliente = self.request.cliente
        return super().form_valid(form)


class EmentarioDespesaListView(LoginRequiredMixin, ListView):
    model = EmentarioDespesa
    template_name = "tesouraria/ementario_despesa_list.html"
    context_object_name = "objects"

    def get_queryset(self):
        return EmentarioDespesa.objects.filter(cliente=self.request.cliente)


class EmentarioDespesaUploadView(LoginRequiredMixin, View):
    template_name = "tesouraria/ementario_despesa_upload.html"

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
            except Exception as e:  # noqa: BLE001
                messages.error(request, f"Erro ao processar o arquivo: {e}")
        return render(request, self.template_name, {"form": form})


class EmentarioDespesaDetailView(LoginRequiredMixin, DetailView):
    model = EmentarioDespesa
    template_name = "tesouraria/ementario_despesa_detail.html"
    context_object_name = "ementario"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)


class FonteReceitaListView(LoginRequiredMixin, ListView):
    model = FonteReceita
    template_name = "tesouraria/fontes_receita_list.html"
    context_object_name = "fontes_receita"
    paginate_by = 10

    def get_queryset(self):
        term = self.request.GET.get("search", "").strip()
        queryset = FonteReceita.objects.filter(cliente=self.request.cliente)

        if term:
            query = Q(nome__icontains=term) | Q(sigla__icontains=term)
            if term.isdigit():
                query |= Q(codigo=term)
            queryset = queryset.filter(query)

        return queryset


class FonteReceitaCreateView(LoginRequiredMixin, CreateView):
    form_class = FonteReceitaForm
    template_name = "tesouraria/fontes_receita_form.html"
    success_url = reverse_lazy("fontes_receita_list")

    def form_valid(self, form):
        form.instance.cliente = self.request.cliente
        return super().form_valid(form)


class ContratoListView(LoginRequiredMixin, ListView):
    model = Contrato
    template_name = "tesouraria/contratos_list.html"
    context_object_name = "contratos"

    def get_queryset(self):
        return Contrato.objects.filter(cliente=self.request.cliente)


class ContratoCreateView(LoginRequiredMixin, CreateView):
    form_class = ContratoForm
    template_name = "tesouraria/contratos_form.html"
    success_url = reverse_lazy("contratos_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        return kwargs


class ContratoDetailView(LoginRequiredMixin, DetailView):
    model = Contrato
    template_name = "tesouraria/contratos_detail.html"
    context_object_name = "contrato"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["anexos"] = self.object.anexos.all()
        context["aditivos"] = self.object.aditivos.all()
        return context


class DespesaListView(LoginRequiredMixin, ListView):
    model = Despesa
    template_name = "tesouraria/despesa_list.html"
    context_object_name = "despesas"
    paginate_by = 10

    def get_queryset(self):
        return Despesa.objects.filter(cliente=self.request.cliente)


class DespesaCreateView(LoginRequiredMixin, CreateView):
    form_class = DespesaForm
    template_name = "tesouraria/despesa_form.html"
    success_url = reverse_lazy("despesas_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        return kwargs


class DespesaDetailView(LoginRequiredMixin, DetailView):
    model = Despesa
    template_name = "tesouraria/despesa_detail.html"
    context_object_name = "despesa"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)


class FornecedorDetailView(LoginRequiredMixin, DetailView):
    model = Fornecedor
    template_name = "tesouraria/fornecedor_detail.html"
    context_object_name = "fornecedor"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["contratos"] = Contrato.objects.filter(fornecedor=self.object)
        context["empenhos"] = Empenho.objects.filter(
            despesa__fornecedor=self.object,
        )
        return context


class ContaBancariaDetailView(LoginRequiredMixin, DetailView):
    model = ContaBancaria
    template_name = "tesouraria/conta_bancaria_detail.html"
    context_object_name = "conta"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["transacoes"] = TransacaoFinanceira.objects.filter(
            conta_bancaria=self.object,
        ).order_by("-data_transacao")
        return context


class ReceitaListView(LoginRequiredMixin, ListView):
    model = Receita
    template_name = "tesouraria/receitas_list.html"
    context_object_name = "receitas"
    paginate_by = 10

    def get_queryset(self):
        cliente = self.request.cliente
        return Receita.objects.filter(cliente=cliente).order_by("-criado_em")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Lista de Receitas"
        return context


class ReceitaDetailView(LoginRequiredMixin, DetailView):
    model = Receita
    template_name = "tesouraria/receita_detail.html"
    context_object_name = "receita"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)


class EmentarioDespesaUpdateView(LoginRequiredMixin, View):
    template_name = "tesouraria/ementario_despesa_update.html"

    def get(self, request, codigo, exercicio_pk):
        exercicio = Exercicio.objects.get(
            cliente=request.cliente,
            pk=exercicio_pk,
        )
        despesa = get_object_or_404(
            EmentarioDespesa,
            cliente=request.cliente,
            exercicio=exercicio,
            codigo=codigo,
        )
        return render(request, self.template_name, {"despesa": despesa})

    def post(self, request, codigo, exercicio_pk):
        exercicio = Exercicio.objects.get(
            cliente=request.cliente,
            pk=exercicio_pk,
        )
        despesa = get_object_or_404(
            EmentarioDespesa,
            cliente=request.cliente,
            exercicio=exercicio,
            codigo=codigo,
        )
        despesa.especificacao = request.POST.get("especificacao")
        despesa.save()
        return redirect("despesa_ementario_create")


class EmentarioDespesaDeleteView(LoginRequiredMixin, View):
    def post(self, request, codigo, exercicio_pk):
        exercicio = Exercicio.objects.get(
            cliente=request.cliente,
            pk=exercicio_pk,
        )

        def excluir_com_filhos(request, exercicio, codigo):
            despesa = get_object_or_404(
                EmentarioDespesa,
                cliente=request.cliente,
                exercicio=exercicio,
                codigo=codigo,
            )
            despesas = EmentarioDespesa.objects.filter(
                cliente=request.cliente,
                exercicio=exercicio,
                codigo_superior=despesa.codigo,
            )
            for d in despesas:
                excluir_com_filhos(request, exercicio, d.codigo)
            EmentarioDespesa.objects.filter(
                cliente=request.cliente,
                exercicio=exercicio,
                codigo=codigo,
            ).delete()

        excluir_com_filhos(request, exercicio, codigo)
        return redirect("despesa_ementario_create")


class EmentarioDespesaCreateView(LoginRequiredMixin, CreateView):
    model = EmentarioDespesa
    form_class = EmentarioDespesaForm
    template_name = "tesouraria/ementario_despesa_form.html"
    success_url = reverse_lazy("despesa_ementario_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        return kwargs


class EmentarioDespesaItemCreateView(LoginRequiredMixin, CreateView):
    model = EmentarioDespesaItem
    form_class = EmentarioDespesaItemForm
    template_name = "tesouraria/ementario_despesa_item_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        ementario_id = self.kwargs.get("ementario_id")
        ementario = get_object_or_404(EmentarioDespesa, pk=ementario_id)
        context["ementario"] = ementario
        return context

    def form_valid(self, form):
        ementario_id = self.kwargs.get("ementario_id")
        ementario = get_object_or_404(EmentarioDespesa, pk=ementario_id)
        form.instance.ementario = ementario
        response = super().form_valid(form)
        messages.success(self.request, "Item adicionado com sucesso")
        return response

    def get_success_url(self):
        ementario_id = self.kwargs.get("ementario_id")
        return reverse_lazy("despesa_ementario_detail", args=[ementario_id])


class LiquidacaoCreateView(LoginRequiredMixin, CreateView):
    form_class = LiquidacaoForm
    template_name = "tesouraria/liquidacao_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.despesa = get_object_or_404(
            Despesa,
            id=self.kwargs.get("despesa_id"),
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["despesa"] = self.despesa
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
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
        if arquivo_formset.is_valid():
            with transaction.atomic():
                liquidacao = form.save()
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
                            cliente=self.despesa.cliente,
                            arquivo=arquivo_file,
                            descricao=descricao,
                        )
                        arquivo_obj.save()

                        anexo = LiquidacaoAnexo(
                            cliente=self.despesa.cliente,
                            liquidacao=liquidacao,
                            arquivo=arquivo_obj,
                            tipo=tipo,
                        )
                        anexo.save()
            messages.success(self.request, "Despesa foi liquidada com sucesso")
            return redirect(self.get_success_url())
        return self.form_invalid(form)

    def get_success_url(self):
        # Redireciona para a página de detalhe da liquidação recém-criada
        return reverse_lazy("despesa_detail", kwargs={"pk": self.despesa.pk})


class LiquidacaoDetailView(LoginRequiredMixin, DetailView):
    model = Liquidacao
    template_name = "tesouraria/liquidacao_detail.html"
    context_object_name = "liquidacao"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)


class FundoMunicipalListView(LoginRequiredMixin, ListView):
    model = FundoMunicipal
    template_name = "tesouraria/fundo_municipal_list.html"
    context_object_name = "fundos_municipais"

    def get_queryset(self):
        return FundoMunicipal.objects.filter(cliente=self.request.cliente)


class FundoMunicipalCreateView(LoginRequiredMixin, CreateView):
    form_class = FundoMunicipalForm
    template_name = "tesouraria/fundo_municipal_form.html"
    success_url = reverse_lazy("fundo_municipal_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        return kwargs


class FundoMunicipalDetailView(LoginRequiredMixin, DetailView):
    model = FundoMunicipal
    template_name = "tesouraria/fundo_municipal_detail.html"
    context_object_name = "fundo_municipal"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)


class EmpenhoLiquidacaoListView(LoginRequiredMixin, View):
    """Exibe os empenhos e liquidações pendentes de pagamento,
    agrupando os valores totais."""

    template_name = "tesouraria/empenho_liquidacao_list.html"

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
        cliente = request.cliente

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


class AditivoContratoCreateView(LoginRequiredMixin, CreateView):
    form_class = AditivoContratoForm
    template_name = "tesouraria/aditivo_contrato_form.html"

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

    def get_success_url(self):
        return reverse_lazy("contrato_detail", kwargs={"pk": self.contrato.pk})


class ReceitaCreateView(LoginRequiredMixin, CreateView):
    form_class = ReceitaForm
    template_name = "tesouraria/receita_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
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
        return reverse_lazy("receitas_list")


class InvestimentoReceitaView(LoginRequiredMixin, TemplateView):
    """View que calcula índices mínimos de investimento.

    Essa view verifica se os índices mínimos de investimento estão sendo
    atendidos para um determinado exercício. O cálculo é feito com base no
    somatório de todas as TransacaoFinanceira de entrada (receita) do
    exercício, comparando o percentual de receita alocada a cada FundoMunicipal
    (através da ContaBancaria) com o percentual mínimo configurado em
    IndiceMinimoInvestimento.

    A view espera um parâmetro GET 'exercicio' com o ID do exercício desejado.
    Se não for fornecido, utiliza o exercício com o ano mais recente.
    """

    template_name = "tesouraria/investimento_receita.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        exercicio_id = self.request.GET.get("exercicio")
        if exercicio_id:
            try:
                exercicio = Exercicio.objects.get(
                    cliente=self.request.cliente,
                    pk=exercicio_id,
                )
            except Exercicio.DoesNotExist:
                exercicio = None
        else:
            exercicio = (
                Exercicio.objects.filter(cliente=self.request.cliente)
                .order_by("-ano")
                .first()
            )

        if not exercicio:
            context["error"] = "Exercício não encontrado."
            return context

        context["exercicio"] = exercicio

        total_receita = (
            TransacaoFinanceira.objects.filter(
                cliente=self.request.cliente,
                exercicio=exercicio,
                tipo="entrada",
                status="realizado",
            ).aggregate(total=Sum("valor"))["total"]
            or 0
        )
        context["total_receita"] = total_receita

        indices = IndiceMinimoInvestimento.objects.filter(
            cliente=self.request.cliente,
            exercicio=exercicio,
        ).select_related("fundo_municipal")
        indices_info = []

        for indice in indices:
            investido = (
                Liquidacao.objects.filter(
                    cliente=self.request.cliente,
                    exercicio=exercicio,
                    tomador=indice.fundo_municipal,
                    e_investimento=True,
                ).aggregate(total=Sum("valor_liquidado"))["total"]
                or 0
            )

            percentage = (
                (investido / total_receita) * 100 if total_receita > 0 else 0
            )

            indices_info.append(
                {
                    "fundo_municipal": indice.fundo_municipal,
                    "percentual_minimo": indice.percentual_minimo,
                    "total_investido": investido,
                    "percentage": percentage,
                    "atendido": percentage >= float(indice.percentual_minimo),
                },
            )

        context["indices"] = indices_info
        return context


class PagamentoCreateView(LoginRequiredMixin, CreateView):
    form_class = PagamentoForm
    template_name = "tesouraria/pagamento_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.despesa = get_object_or_404(
            Despesa,
            pk=kwargs["pk"],
            cliente=request.cliente,
        )
        if self.despesa.status != "liquidada":
            messages.error(
                request,
                "Apenas despesas liquidadas podem ser pagas",
            )
            return redirect("despesa_detail", pk=self.despesa.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = self.request.cliente
        kwargs["despesa"] = self.despesa
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        anexo_formset = formset_factory(
            PagamentoAnexoForm,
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
                pagamento = form.save()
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
                            cliente=pagamento.cliente,
                            arquivo=arquivo_file,
                            descricao=descricao,
                        )
                        arquivo_obj.save()

                        anexo = PagamentoAnexo(
                            cliente=pagamento.cliente,
                            pagamento=pagamento,
                            arquivo=arquivo_obj,
                            tipo=tipo,
                        )
                        anexo.save()
            messages.success(
                self.request,
                "Pagamento foi cadastrado com sucesso",
            )
            return redirect("despesa_detail", pk=self.despesa.pk)
        return self.form_invalid(form)


class FonteReceitaDetailView(LoginRequiredMixin, DetailView):
    model = FonteReceita
    template_name = "tesouraria/fonte_receita_detail.html"
    context_object_name = "fonte_receita"

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.cliente)


class FonteReceitaAutocompleteView(LoginRequiredMixin, AutocompleteView):
    model = FonteReceita
    query_by = ["nome"]


@login_required
def vincular_fonte_receita_a_conta_bancaria(request, pk):
    conta = get_object_or_404(ContaBancaria, cliente=request.cliente, pk=pk)

    if conta.fonte_receita:
        return redirect("conta_bancaria_detail", pk=pk)

    if request.method == "POST":
        form = ContaBancariaVinculoFonteReceitaForm(request.POST)
        if form.is_valid():
            conta.fonte_receita = form.cleaned_data.get("fonte_receita")
            conta.save()
            conciliar_receitas.delay(
                request.cliente.pk,
                conta.fonte_receita.pk,
                conta.pk,
            )
            messages.success(
                request,
                "Fonte de receita vinculada com sucesso",
            )
            return redirect("conta_bancaria_detail", pk=pk)
        messages.error(
            request,
            "Erro ao vincular fonte de receita. Verifique os dados",
        )
    else:
        form = ContaBancariaVinculoFonteReceitaForm()

    return render(
        request,
        "tesouraria/conta_bancaria_vincular_fonte_receita.html",
        {"conta": conta, "form": form},
    )


@login_required
def vincular_fundo_municipal_a_conta_bancaria(request, pk):
    conta = get_object_or_404(ContaBancaria, cliente=request.cliente, pk=pk)

    if conta.fundo_municipal:
        return redirect("conta_bancaria_detail", pk=pk)

    if request.method == "POST":
        form = ContaBancariaVinculoFundoMunicipalForm(request.POST)
        if form.is_valid():
            conta.fundo_municipal = form.cleaned_data.get("fundo_municipal")
            conta.save()
            messages.success(
                request,
                "Fundo municipal vinculado com sucesso",
            )
            return redirect("conta_bancaria_detail", pk=pk)
        messages.error(
            request,
            "Erro ao vincular fundo municipal. Verifique os dados",
        )
    else:
        form = ContaBancariaVinculoFundoMunicipalForm()

    return render(
        request,
        "tesouraria/conta_bancaria_vincular_fundo_municipal.html",
        {"conta": conta, "form": form},
    )


class FundoMunicipalAutocompleteView(LoginRequiredMixin, AutocompleteView):
    model = FundoMunicipal
    query_by = ["nome"]


class DashboardFinanceiroView(LoginRequiredMixin, TemplateView):
    """Dashboard unificado de pendências e índices de investimento."""

    template_name = "tesouraria/dashboard_financeiro.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cliente = self.request.cliente

        # --- Pendências ---
        empenhados = Empenho.objects.filter(
            cliente=cliente,
            despesa__status="empenhada",
        )
        liquidados = Liquidacao.objects.filter(
            cliente=cliente,
            despesa__status="liquidada",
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

        context["empenhados"] = empenhados
        context["liquidados"] = liquidados
        context["total_empenhados"] = total_empenhados
        context["total_liquidados"] = total_liquidados

        # --- Índices de Investimento ---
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
            exercicio = (
                Exercicio.objects.filter(cliente=cliente)
                .order_by("-ano")
                .first()
            )

        if not exercicio:
            context["exercicio_error"] = "Exercício não encontrado."
            return context

        context["exercicio"] = exercicio

        total_receita = (
            TransacaoFinanceira.objects.filter(
                cliente=cliente,
                exercicio=exercicio,
                tipo="entrada",
                status="realizado",
            ).aggregate(total=Sum("valor"))["total"]
            or 0
        )
        context["total_receita"] = total_receita

        indices = IndiceMinimoInvestimento.objects.filter(
            cliente=cliente,
            exercicio=exercicio,
        ).select_related("fundo_municipal")

        indices_info = []
        for indice in indices:
            investido = (
                Liquidacao.objects.filter(
                    cliente=cliente,
                    exercicio=exercicio,
                    tomador=indice.fundo_municipal,
                    e_investimento=True,
                ).aggregate(total=Sum("valor_liquidado"))["total"]
                or 0
            )
            percentage = (
                (investido / total_receita) * 100 if total_receita > 0 else 0
            )
            indices_info.append(
                {
                    "fundo_municipal": indice.fundo_municipal,
                    "percentual_minimo": indice.percentual_minimo,
                    "total_investido": investido,
                    "percentage": percentage,
                    "atendido": percentage >= float(indice.percentual_minimo),
                },
            )

        context["indices"] = indices_info

        return context
