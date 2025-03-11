from django.contrib import admin

from .models import ContaBancaria
from .models import Exercicio
from .models import FonteReceita
from .models import FundoMunicipal
from .models import IndiceMinimoInvestimento
from .models import Receita
from .models import TransacaoFinanceira

admin.site.register(Exercicio)
admin.site.register(FundoMunicipal)
admin.site.register(IndiceMinimoInvestimento)
admin.site.register(FonteReceita)
admin.site.register(ContaBancaria)
admin.site.register(Receita)
admin.site.register(TransacaoFinanceira)
