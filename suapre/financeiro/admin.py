from django.contrib import admin

from .models import ContaBancaria
from .models import Despesa
from .models import DespesaFuncionario
from .models import EmentarioDespesa
from .models import EmentarioDespesaItem
from .models import Empenho
from .models import Exercicio
from .models import FonteReceita
from .models import FundoMunicipal
from .models import IndiceMinimoInvestimentoReceita
from .models import Receita
from .models import TipoRetencaoFonte
from .models import TransacaoFinanceira

admin.site.register(Exercicio)
admin.site.register(FundoMunicipal)
admin.site.register(IndiceMinimoInvestimentoReceita)
admin.site.register(FonteReceita)
admin.site.register(ContaBancaria)
admin.site.register(Receita)
admin.site.register(TransacaoFinanceira)
admin.site.register(EmentarioDespesa)
admin.site.register(EmentarioDespesaItem)
admin.site.register(Despesa)
admin.site.register(Empenho)
admin.site.register(TipoRetencaoFonte)
admin.site.register(DespesaFuncionario)
