import logging
from datetime import datetime

import httpx
import pytz
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from suapre.cliente.models import Cliente
from suapre.tesouraria.models import Exercicio
from suapre.tesouraria.models import FonteReceita
from suapre.tesouraria.models import FundoMunicipal
from suapre.tesouraria.models import IndiceMinimoInvestimento

logger = logging.getLogger(__name__)

API_URL = "https://demonstrativos.api.daf.bb.com.br/v1/demonstrativo/daf/beneficiario"


@receiver(post_save, sender=Cliente)
def cadastrar_fontes_de_receita(sender, instance, created, **kwargs):
    if not created:
        return

    data = {"nomeBeneficiarioEntrada": instance.nome.upper()}

    try:
        response = httpx.post(url=API_URL, json=data, verify=False)
        response.raise_for_status()
        parsed = response.json()

        if "listaFundo" not in parsed:
            logger.warning("Resposta inesperada da API: %s", response.text)
            return

        with transaction.atomic():
            for fundo in parsed["listaFundo"]:
                FonteReceita.objects.create(
                    cliente=instance,
                    nome=fundo["nomeFundoSaida"],
                    sigla=fundo["siglaFundoSaida"],
                    codigo=fundo["codigoFundoBaseSaida"],
                )

        logger.info(
            "Fontes de receita criadas para o cliente %s",
            instance.nome,
        )
    except httpx.RequestError:
        logger.exception("Erro na requisição à API do Banco do Brasil")
    except Exception:
        logger.exception(
            "Erro inesperado ao processar o cliente %s",
            instance.nome,
        )


@receiver(post_save, sender=Cliente)
def cadastrar_fundos_municipais(sender, instance, created, **kwargs):
    if created:
        local_tz = pytz.timezone("America/Sao_Paulo")
        local_time = datetime.now(local_tz)

        fundos = [
            {
                "nome": "EDUCAÇÃO",
                "descricao": "Fundo Municipal para Educação",
                "percentual": "25.00",
            },
            {
                "nome": "SAÚDE",
                "descricao": "Fundo Municipal para Saúde",
                "percentual": "15.00",
            },
        ]

        with transaction.atomic():
            for fundo_data in fundos:
                fundo = FundoMunicipal.objects.create(
                    cliente=instance,
                    nome=fundo_data["nome"],
                    descricao=fundo_data["descricao"],
                    status="ativo",
                    criado_em=local_time,
                    atualizado_em=local_time,
                )

                exercicio = Exercicio.objects.get_or_create(
                    cliente=instance,
                    ano=local_time.year,
                    status="ativo",
                    descricao=f"Exercício de {local_time.year}",
                    criado_em=local_time,
                    atualizado_em=local_time,
                )

                IndiceMinimoInvestimento.objects.create(
                    cliente=instance,
                    fundo_municipal=fundo,
                    exercicio=exercicio[0],
                    percentual_minimo=fundo_data["percentual"],
                    criado_em=local_time,
                    atualizado_em=local_time,
                )
