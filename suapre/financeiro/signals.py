import logging
from datetime import datetime

import httpx
import pytz
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from suapre.cliente.models import Cliente
from suapre.financeiro.models import EmentarioDespesa
from suapre.financeiro.models import EmentarioDespesaItem
from suapre.financeiro.models import Exercicio
from suapre.financeiro.models import FonteReceita
from suapre.financeiro.models import FundoMunicipal
from suapre.financeiro.models import IndiceMinimoInvestimentoReceita

from .models import ContaBancaria
from .models import ContaBancariaFonteReceita
from .models import TransacaoFinanceira

logger = logging.getLogger(__name__)

API_URL = "https://demonstrativos.api.daf.bb.com.br/v1/demonstrativo/daf/beneficiario"


@receiver(post_save, sender=Cliente)
def cadastrar_fontes_de_receita(sender, instance, created, **kwargs):
    if not created or instance.tipo == "consorcio":
        return

    data = {"nomeBeneficiarioEntrada": instance.municipio.upper()}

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
                    e_propria=False,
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
    if not created or instance.tipo == "consorcio":
        return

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
        exercicio = Exercicio.objects.create(
            cliente=instance,
            ano=local_time.year,
            status="ativo",
            descricao=f"Exercício de {local_time.year}",
            criado_em=local_time,
            atualizado_em=local_time,
        )

        for fundo_data in fundos:
            fundo = FundoMunicipal.objects.create(
                cliente=instance,
                nome=fundo_data["nome"],
                descricao=fundo_data["descricao"],
                status="ativo",
                criado_em=local_time,
                atualizado_em=local_time,
            )

            IndiceMinimoInvestimentoReceita.objects.create(
                cliente=instance,
                fundo=fundo,
                exercicio=exercicio,
                percentual=fundo_data["percentual"],
                criado_em=local_time,
                atualizado_em=local_time,
            )


@receiver(post_save, sender=EmentarioDespesa)
def criar_itens_ementario(sender, instance, created, **kwargs):
    if created:
        # Verifica se já existem itens para evitar duplicação
        if not instance.itens.exists():
            # Criação do item DESPESAS CORRENTAS (código 3)
            with transaction.atomic():
                EmentarioDespesaItem.objects.create(
                    ementario=instance,
                    codigo="3",
                    especificacao="DESPESAS CORRENTES",
                )

                # Criação dos filhos de DESPESAS CORRENTES
                filhos_correntes = [
                    ("3.1", "SERVIÇOS"),
                    ("3.2", "PRODUTOS"),
                    ("3.3", "GASTO COM PESSOAL"),
                ]

                for codigo, especificacao in filhos_correntes:
                    EmentarioDespesaItem.objects.create(
                        ementario=instance,
                        codigo=codigo,
                        especificacao=especificacao,
                        codigo_superior="3",
                    )

                # Criação do item DESPESAS DE CAPITAL (código 4)
                EmentarioDespesaItem.objects.create(
                    ementario=instance,
                    codigo="4",
                    especificacao="DESPESAS DE CAPITAL",
                )


@receiver(post_save, sender=TransacaoFinanceira)
def atualizar_saldos_transacao(sender, instance, created, **kwargs):
    """Atualiza os saldos quando uma TransacaoFinanceira é criada."""
    if not created:
        return

    with transaction.atomic():
        # Atualiza saldo da conta bancária
        conta_bancaria = ContaBancaria.objects.select_for_update().get(
            pk=instance.conta_bancaria.pk,
        )
        if instance.tipo == "entrada":
            conta_bancaria.saldo_atual += instance.valor
        else:  # saida
            conta_bancaria.saldo_atual -= instance.valor
        conta_bancaria.save()

        # Se tiver fonte, atualiza saldo da fonte e da relação conta-fonte
        if instance.fonte:
            fonte = FonteReceita.objects.select_for_update().get(
                pk=instance.fonte.pk,
            )
            if instance.tipo == "entrada":
                fonte.saldo += instance.valor
            else:  # saida
                fonte.saldo -= instance.valor
            fonte.save()

            # Atualiza ContaBancariaFonteReceita
            conta_fonte = (
                ContaBancariaFonteReceita.objects.select_for_update()
                .filter(conta_bancaria=conta_bancaria, fonte_receita=fonte)
                .first()
            )
            if conta_fonte:
                if instance.tipo == "entrada":
                    conta_fonte.saldo += instance.valor
                else:  # saida
                    conta_fonte.saldo -= instance.valor
                conta_fonte.save()
