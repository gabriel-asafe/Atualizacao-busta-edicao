from django.urls import path

from .views import AditivoContratoCreateView
from .views import ConfirmarPagamentoDespesaPessoalView
from .views import ContaBancariaCreateView
from .views import ContaBancariaDetailView
from .views import ContaBancariaFonteReceitaView
from .views import ContaBancariaListView
from .views import ContaBancariaUpdateView
from .views import ContratoCreateView
from .views import ContratoDetailApiView
from .views import ContratoDetailView
from .views import ContratoListView
from .views import ContratoUpdateView
from .views import DashboardFinanceiroView
from .views import DespesaCreateView
from .views import DespesaDetailView
from .views import DespesaListView
from .views import DespesaPessoalDetailView
from .views import EmentarioDespesaCreateView
from .views import EmentarioDespesaDetailView
from .views import EmentarioDespesaItemCreateView
from .views import EmentarioDespesaItemDetailView
from .views import EmentarioDespesaListView
from .views import EmpenhoCreateView
from .views import EmpenhoDetailView
from .views import EmpenhoListView
from .views import ExercicioCreateView
from .views import ExercicioListView
from .views import FonteReceitaAutocompleteView
from .views import FonteReceitaCreateView
from .views import FonteReceitaDetailView
from .views import FonteReceitaListView
from .views import FonteReceitaUpdateView
from .views import FornecedorContratosApiView
from .views import FornecedorCreateView
from .views import FornecedorDetailView
from .views import FornecedorListView
from .views import FornecedorUpdateView
from .views import FuncionarioCreateView
from .views import FuncionarioDetailView
from .views import FuncionarioListView
from .views import FundoMunicipalAutocompleteView
from .views import FundoMunicipalCreateView
from .views import FundoMunicipalDetailView
from .views import FundoMunicipalListView
from .views import FundoMunicipalReceitasView
from .views import FundoMunicipalUpdateView
from .views import IndiceMinimoInvestimentoDespesaCreateView
from .views import LiquidacaoCreateView
from .views import LiquidacaoDetailView
from .views import LiquidacaoListView
from .views import PagamentoCreateView
from .views import PagamentoDetailView
from .views import PagamentoListView

from .views import ReceitaCreateView
from .views import ReceitaDetailView
from .views import ReceitaListView
from .views import RetencaoFonteCreateView
from .views import RetencaoFonteDeleteView
from .views import TipoRetencaoFonteCreateView
from .views import TipoRetencaoFonteDetailView
from .views import TipoRetencaoFonteListView
from .views import TipoRetencaoFontePercentualApiView
from .views import TipoRetencaoFonteUpdateView
from .views import TransacaoFinanceiraDetailView
from .views import TransacaoFinanceiraListView
from .views import fontes_por_conta_bancaria
from .views import vincular_fundo_municipal_a_conta_bancaria

app_name = "financeiro"
urlpatterns = [
    path("exercicios/", ExercicioListView.as_view(), name="exercicios_list"),
    path(
        "exercicios/novo/",
        ExercicioCreateView.as_view(),
        name="exercicio_create",
    ),
    path(
        "fornecedores/",
        FornecedorListView.as_view(),
        name="fornecedores_list",
    ),
    path(
        "fornecedores/novo/",
        FornecedorCreateView.as_view(),
        name="fornecedor_create",
    ),
    path(
        "funcionarios/",
        FuncionarioListView.as_view(),
        name="funcionarios_list",
    ),
    path(
        "funcionarios/novo/",
        FuncionarioCreateView.as_view(),
        name="funcionario_create",
    ),
    path(
        "funcionarios/<int:pk>/",
        FuncionarioDetailView.as_view(),
        name="funcionario_detail",
    ),
    path(
        "contas-bancarias/",
        ContaBancariaListView.as_view(),
        name="contas_bancarias_list",
    ),
    path(
        "contas-bancarias/novo/",
        ContaBancariaCreateView.as_view(),
        name="conta_bancaria_create",
    ),
    path(
        "fontes-receita/",
        FonteReceitaListView.as_view(),
        name="fontes_receita_list",
    ),
    path(
        "fontes-receita/novo/",
        FonteReceitaCreateView.as_view(),
        name="fonte_receita_create",
    ),
    path("contratos/", ContratoListView.as_view(), name="contratos_list"),
    path(
        "contratos/novo/",
        ContratoCreateView.as_view(),
        name="contrato_create",
    ),
    path(
        "contratos/<int:pk>/",
        ContratoDetailView.as_view(),
        name="contrato_detail",
    ),
    path(
        "contratos/<int:pk>/editar/",
        ContratoUpdateView.as_view(),
        name="contrato_update",
    ),
    path(
        "contratos/<int:contrato_id>/aditivos/novo",
        AditivoContratoCreateView.as_view(),
        name="aditivo_contrato_create",
    ),
    path("despesas/", DespesaListView.as_view(), name="despesas_list"),
    path("despesas/nova/", DespesaCreateView.as_view(), name="despesa_create"),
    path(
        "despesas/<int:pk>/",
        DespesaDetailView.as_view(),
        name="despesa_detail",
    ),
    path(
        "despesas/<int:despesa_id>/empenhos/<int:empenho_id>/liquidar/",
        LiquidacaoCreateView.as_view(),
        name="liquidacao_create",
    ),
    path(
        "liquidacoes/<int:pk>/pagar/",
        PagamentoCreateView.as_view(),
        name="pagamento_create",
    ),
    path(
        "fornecedor/<int:pk>/",
        FornecedorDetailView.as_view(),
        name="fornecedor_detail",
    ),
    path(
        "conta-bancaria/<int:pk>/",
        ContaBancariaDetailView.as_view(),
        name="conta_bancaria_detail",
    ),
    path(
        "conta-bancaria/<int:pk>/editar/",
        ContaBancariaUpdateView.as_view(),
        name="conta_bancaria_update",
    ),
    path(
        "conta-bancaria/<int:conta_pk>/transacoes/",
        TransacaoFinanceiraListView.as_view(),
        name="transacao_financeira_list",
    ),
    path(
        "transacao/<int:pk>/",
        TransacaoFinanceiraDetailView.as_view(),
        name="transacao_financeira_detail",
    ),
    path("receitas/novo/", ReceitaCreateView.as_view(), name="receita_create"),
    path("receitas/", ReceitaListView.as_view(), name="receitas_list"),
    path(
        "receitas/<int:pk>/",
        ReceitaDetailView.as_view(),
        name="receita_detail",
    ),
    path(
        "despesas/ementarios/",
        EmentarioDespesaListView.as_view(),
        name="despesa_ementario_list",
    ),
    path(
        "despesas/ementarios/<int:pk>/",
        EmentarioDespesaDetailView.as_view(),
        name="despesa_ementario_detail",
    ),
    path(
        "despesas/ementarios/novo/",
        EmentarioDespesaCreateView.as_view(),
        name="despesa_ementario_create",
    ),
    path(
        "despesas/ementarios/<int:ementario_id>/itens/novo/",
        EmentarioDespesaItemCreateView.as_view(),
        name="despesa_ementario_item_create",
    ),
    path(
        "liquidacao/<int:pk>/",
        LiquidacaoDetailView.as_view(),
        name="liquidacao_detail",
    ),
    path(
        "fundos-municipais/",
        FundoMunicipalListView.as_view(),
        name="fundo_municipal_list",
    ),
    path(
        "fundos-municipais/novo",
        FundoMunicipalCreateView.as_view(),
        name="fundo_municipal_create",
    ),
    path(
        "fundos-municipais/<int:pk>/",
        FundoMunicipalDetailView.as_view(),
        name="fundo_municipal_detail",
    ),
    path(
        "fontes-receita/<int:pk>/",
        FonteReceitaDetailView.as_view(),
        name="fonte_receita_detail",
    ),
    path(
        "fontes-receita/<int:pk>/editar/",
        FonteReceitaUpdateView.as_view(),
        name="fonte_receita_update",
    ),
    path(
        "fontes-receita-autocomplete/",
        FonteReceitaAutocompleteView.as_view(),
        name="fonte_receita_autocomplete",
    ),
    path(
        "contas-bancarias/<int:pk>/fontes-receita",
        ContaBancariaFonteReceitaView.as_view(),
        name="conta_bancaria_fonte_receita",
    ),
    path(
        "contas-bancarias/<int:pk>/vincular-fundo-municipal",
        vincular_fundo_municipal_a_conta_bancaria,
        name="vincular_fundo_municipal_a_conta_bancaria",
    ),
    path(
        "fundo-municipal-autocomplete/",
        FundoMunicipalAutocompleteView.as_view(),
        name="fundo_municipal_autocomplete",
    ),
    path(
        "dashboard/",
        DashboardFinanceiroView.as_view(),
        name="dashboard",
    ),
    path(
        "fundos-municipais/<int:pk>/editar/",
        FundoMunicipalUpdateView.as_view(),
        name="fundo_municipal_update",
    ),
    path(
        "fornecedores/<int:pk>/editar/",
        FornecedorUpdateView.as_view(),
        name="fornecedor_update",
    ),
    path(
        "api/fornecedores/<int:pk>/contratos/",
        FornecedorContratosApiView.as_view(),
        name="fornecedor_contratos",
    ),
    path(
        "api/contratos/<int:pk>/",
        ContratoDetailApiView.as_view(),
        name="fornecedor_contratos",
    ),
    path(
        "tipos-retencao/",
        TipoRetencaoFonteListView.as_view(),
        name="tipo_retencao_fonte_list",
    ),
    path(
        "tipos-retencao/novo/",
        TipoRetencaoFonteCreateView.as_view(),
        name="tipo_retencao_fonte_create",
    ),
    path(
        "tipos-retencao/<int:pk>/",
        TipoRetencaoFonteDetailView.as_view(),
        name="tipo_retencao_fonte_detail",
    ),
    path(
        "tipos-retencao/<int:pk>/editar/",
        TipoRetencaoFonteUpdateView.as_view(),
        name="tipo_retencao_fonte_update",
    ),
    path(
        "api/tipos-retencao/<int:pk>/percentual/",
        TipoRetencaoFontePercentualApiView.as_view(),
        name="tipo_retencao_fonte_percentual",
    ),
    path(
        "liquidacoes/",
        LiquidacaoListView.as_view(),
        name="liquidacoes_list",
    ),
    path(
        "pagamentos/",
        PagamentoListView.as_view(),
        name="pagamentos_list",
    ),
    path(
        "pagamentos/<int:pk>/",
        PagamentoDetailView.as_view(),
        name="pagamento_detail",
    ),

    path(
        "despesas/<int:pk>/empenhar/",
        EmpenhoCreateView.as_view(),
        name="empenho_create",
    ),
    path(
        "empenhos/",
        EmpenhoListView.as_view(),
        name="empenhos_list",
    ),
    path(
        "empenhos/<int:pk>/",
        EmpenhoDetailView.as_view(),
        name="empenho_detail",
    ),
    path(
        "fundo-municipal/<int:pk>/receitas/",
        FundoMunicipalReceitasView.as_view(),
        name="fundo_municipal_receitas",
    ),
    path(
        "ementario-despesa/item/<int:pk>/",
        EmentarioDespesaItemDetailView.as_view(),
        name="ementario_despesa_item_detail",
    ),
    path(
        "ementario-despesa/item/<int:pk>/indice-minimo-investimento",
        IndiceMinimoInvestimentoDespesaCreateView.as_view(),
        name="indice_minimo_investimento_despesa_create",
    ),
    path(
        "liquidacao/<int:pk>/retencao",
        RetencaoFonteCreateView.as_view(),
        name="retencao_fonte_create",
    ),
    path(
        "retencao/<int:pk>/delete",
        RetencaoFonteDeleteView.as_view(),
        name="retencao_fonte_delete",
    ),
    path(
        "api/fontes_por_conta/",
        fontes_por_conta_bancaria,
        name="fontes_por_conta",
    ),
    path(
        "despesas-pessoal-processadas/<int:pk>/",
        DespesaPessoalDetailView.as_view(),
        name="despesa_pessoal_detail",
    ),
    path(
        "despesas-pessoal-processadas/<int:pk>/confirmar-pagamento/",
        ConfirmarPagamentoDespesaPessoalView.as_view(),
        name="confirmar_pagamento_despesa_pessoal",
    ),
]
