from django.contrib import admin

from .models import Exercicio
from .models import FonteArrecadacao
from .models import FundoMunicipal
from .models import IndiceMinimoInvestimento

admin.site.register(Exercicio)
admin.site.register(FundoMunicipal)
admin.site.register(IndiceMinimoInvestimento)
admin.site.register(FonteArrecadacao)
