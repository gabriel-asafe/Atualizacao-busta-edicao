import logging

import httpx
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from suapre.cliente.models import Cliente
from suapre.tesouraria.models import FonteReceita

logger = logging.getLogger(__name__)

API_URL = "https://demonstrativos.api.daf.bb.com.br/v1/demonstrativo/daf/beneficiario"


@receiver(post_save, sender=Cliente)
def cliente_post_save(sender, instance, created, **kwargs):
    if not created:
        return

    data = {"nomeBeneficiarioEntrada": instance.nome.upper()}

    try:
        response = httpx.post(url=API_URL, json=data, verify=False)  # noqa: S501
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
