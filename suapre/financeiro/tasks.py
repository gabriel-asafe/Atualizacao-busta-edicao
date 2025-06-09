import logging
from datetime import datetime
from decimal import Decimal

import httpx
import pytz
from celery import shared_task
from django.db import transaction

from suapre.cliente.models import Cliente
from suapre.financeiro.models import ContaBancaria
from suapre.financeiro.models import Exercicio
from suapre.financeiro.models import Receita
from suapre.financeiro.models import TransacaoFinanceira

logger = logging.getLogger(__name__)


def request_bb_api(nome, payload):
    apis = {
        "beneficiario": (
            "https://demonstrativos.api.daf.bb.com.br/v1/demonstrativo/daf/beneficiario"
        ),
        "fonte": (
            "https://demonstrativos.api.daf.bb.com.br/v1/demonstrativo/daf/consulta"
        ),
    }

    try:
        response = httpx.post(
            url=apis[nome],
            json=payload,
            verify=False,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError:
        logger.exception("Erro na API de %s: %s", nome, response.text)
    except (httpx.RequestError, ValueError):
        logger.exception("Falha ao acessar API de %s", nome)
    return None


def extrair_total_receita(ocorrencias):
    chave = "TOTAL NA DATA"
    for oco in ocorrencias:
        if chave in oco.get("nomeBeneficio", ""):
            try:
                return Decimal(
                    oco["nomeBeneficio"]
                    .strip()
                    .split(" ")[-1][:-1]
                    .replace(".", "")
                    .replace(",", "."),
                )
            except (IndexError, ValueError):
                logger.exception("Erro ao converter valor de receita: %s", oco)
    return 0.0


def registrar_receita(**kwargs):
    cliente = kwargs["cliente"]
    exercicio = kwargs["exercicio"]
    fonte = kwargs["fonte"]
    conta = kwargs.get("conta")
    total = kwargs["total"]
    data = kwargs["data"]

    receita = Receita.objects.filter(
        cliente=cliente,
        exercicio=exercicio,
        fonte=fonte,
        data_recebimento=data,
    ).first()

    if receita:
        diferenca = total - receita.valor
        if not diferenca:
            msg = (
                "Receita da fonte %s no valor de %s para cliente %s na data %s"
                " já existe"
            )
            logger.info(
                msg,
                fonte,
                total,
                cliente,
                data,
            )
            return

        with transaction.atomic():
            receita.valor += diferenca
            receita.save()

            if conta:
                transacao = receita.transacao
                transacao.valor += diferenca
                transacao.save()
                conta.saldo_atual += diferenca
                conta.save()

                # Update ContaBancariaFonteReceita
                conta_fonte = conta.relacoes_fontes_receita.filter(
                    fonte_receita=fonte,
                ).first()
                if conta_fonte:
                    conta_fonte.saldo += diferenca
                    conta_fonte.save()
                    fonte.saldo += diferenca
                    fonte.save()

            logger.info(
                (
                    "Receita da fonte %s para cliente %s ajustada em %s na"
                    " data %s. Novo total: %s"
                ),
                fonte,
                cliente,
                diferenca,
                data,
                receita.valor,
            )
        return

    descricao = f"Receita de {total} da fonte {fonte.nome}"
    if conta:
        with transaction.atomic():
            t = TransacaoFinanceira.objects.create(
                cliente=cliente,
                exercicio=exercicio,
                conta_bancaria=conta,
                tipo="entrada",
                descricao=f"Entrada de receita da fonte {fonte.nome}",
                valor=total,
                data_transacao=data,
                status="realizado",
                fonte=fonte,
            )

            Receita.objects.create(
                cliente=cliente,
                exercicio=exercicio,
                fonte=fonte,
                descricao=descricao,
                valor=total,
                data_recebimento=data,
                status="arrecadada",
                transacao=t,
            )
    else:
        logger.warning(
            "Cliente %s não tem conta vinculada à fonte %s",
            cliente.nome,
            fonte.nome,
        )
        Receita.objects.create(
            cliente=cliente,
            exercicio=exercicio,
            fonte=fonte,
            descricao=descricao,
            valor=total,
            data_recebimento=data,
            status="nao_conciliada",
        )


@shared_task
def obter_receitas(*args, **kwargs):
    tz = pytz.timezone("America/Sao_Paulo")

    if data := kwargs.get("data"):
        try:
            local_time = datetime.strptime(data, "%Y-%m-%d").astimezone(tz)
        except ValueError:
            logging.exception("Data foi informada, mas formato está incorreto")
    else:
        local_time = datetime.now(tz)

    ano_atual = local_time.strftime("%Y")

    clientes = Cliente.objects.filter(ativo=True).prefetch_related(
        "fontes_receita",
    )

    for cliente in clientes:
        exercicio = Exercicio.objects.filter(
            cliente=cliente,
            ano=ano_atual,
            status="ativo",
        ).first()
        if not exercicio:
            logger.error(
                "Cliente %s não tem exercício cadastrado para o ano %s",
                cliente.nome,
                ano_atual,
            )
            continue

        beneficiario_payload = {
            "nomeBeneficiarioEntrada": cliente.municipio.upper(),
        }
        beneficiario_parsed = request_bb_api(
            "beneficiario",
            beneficiario_payload,
        )

        if (
            not beneficiario_parsed
            or "listaBeneficiario" not in beneficiario_parsed
        ):
            continue

        try:
            codigo_beneficiario = beneficiario_parsed["listaBeneficiario"][0][
                "codigoBeneficiarioSaida"
            ]
        except (IndexError, KeyError):
            logger.exception(
                "Resposta inesperada da API de beneficiário: %s",
                beneficiario_parsed,
            )
            continue

        for fonte in cliente.fontes_receita.filter(
            e_propria=False,
        ):
            fonte_payload = {
                "codigoBeneficiario": codigo_beneficiario,
                "codigoFundo": fonte.codigo,
                "dataInicio": local_time.strftime("%d.%m.%Y"),
                "dataFim": local_time.strftime("%d.%m.%Y"),
            }

            fonte_parsed = request_bb_api("fonte", fonte_payload)
            if not fonte_parsed or "quantidadeOcorrencia" not in fonte_parsed:
                continue

            total = extrair_total_receita(fonte_parsed["quantidadeOcorrencia"])
            if total <= 0:
                continue

            # Get the first active conta bancaria linked to this fonte
            conta = ContaBancaria.objects.filter(
                contabancariafontereceita__fonte_receita=fonte,
                status="ativo",
            ).first()

            registrar_receita(
                cliente=cliente,
                exercicio=exercicio,
                fonte=fonte,
                conta=conta,
                total=total,
                data=local_time,
            )


def get_or_raise(model, pk):
    try:
        return model.objects.get(pk=pk)
    except model.DoesNotExist as e:
        msg = f"{model.__name__} {pk} não encontrado"
        raise ValueError(msg) from e


@shared_task
def conciliar_receitas(cliente_id, conta_id):
    cliente = get_or_raise(Cliente, cliente_id)
    conta = get_or_raise(ContaBancaria, conta_id)

    fontes = [
        rel.fonte_receita
        for rel in conta.relacoes_fontes_receita.filter(
            fonte_receita__e_propria=False,
        )
    ]
    if not fontes:
        msg = (
            f"[conciliar_receitas] ContaBancaria (id={conta.pk}) do cliente "
            f"(id={cliente.pk}) "
            "não possui fontes de receita vinculadas.",
        )
        logger.warning(
            msg,
        )
        return

    with transaction.atomic():
        for fonte in fontes:
            nao_conciliadas = Receita.objects.filter(
                cliente=cliente,
                fonte=fonte,
                status="nao_conciliada",
            )
            for receita in nao_conciliadas:
                t = TransacaoFinanceira.objects.create(
                    cliente=cliente,
                    exercicio=receita.exercicio,
                    conta_bancaria=conta,
                    tipo="entrada",
                    descricao=f"Entrada de receita da fonte {fonte.nome}",
                    valor=receita.valor,
                    data_transacao=receita.data_recebimento,
                    status="realizado",
                    fonte=fonte,
                )
                fonte.saldo += receita.valor
                fonte.save()
                conta.saldo_atual += receita.valor

                # Update ContaBancariaFonteReceita
                conta_fonte = conta.relacoes_fontes_receita.filter(
                    fonte_receita=fonte,
                ).first()
                if conta_fonte:
                    conta_fonte.saldo += receita.valor
                    conta_fonte.save()

                receita.transacao = t
                receita.status = "arrecadada"
                receita.save()
        conta.save()
