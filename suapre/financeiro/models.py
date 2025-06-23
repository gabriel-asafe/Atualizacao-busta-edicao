from typing import override

from django.db import models
from django.db import transaction
from django.db.models import Q
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _

from suapre.cliente.models import Cliente
from suapre.comum.models import Arquivo
from suapre.comum.models import DocumentoFiscal
from suapre.comum.models import Funcionario

# ====== CHOICES ======
CONTRATO_STATUS_CHOICES = [
    ("ativo", "Ativo"),
    ("finalizado", "Finalizado"),
    ("cancelado", "Cancelado"),
]

EXERCICIO_STATUS_CHOICES = [
    ("ativo", "Em Curso"),
    ("finalizado", "Finalizado"),
]

DOCUMENTO_TIPO_CHOICES = [
    ("nota_fiscal", "Nota Fiscal"),
    ("recibo", "Recibo"),
    ("certidao", "Certidão"),
    ("boleto", "Boleto Bancário"),
    ("fatura", "Fatura"),
    ("cupom_fiscal", "Cupom Fiscal"),
    ("outro", "Outro"),
]

TRANSACAO_TIPO_CHOICES = [
    ("entrada", "Entrada"),
    ("saida", "Saída"),
]

TRANSACAO_STATUS_CHOICES = [
    ("pendente", "Pendente"),
    ("autorizado", "Autorizado"),
    ("realizado", "Realizado"),
    ("cancelado", "Cancelado"),
]

RECEITA_STATUS_CHOICES = [
    ("prevista", "Prevista"),  # Receita esperada, mas ainda não recebida
    ("arrecadada", "Arrecadada"),  # Receita efetivamente recebida
    (
        "nao_conciliada",
        "Não Conciliada",
    ),  # Receita recebida no banco, mas sem identificação no sistema
    (
        "em_restituicao",
        "Em Restituição",
    ),  # Receita recebida, mas sujeita a devolução
    ("cancelada", "Cancelada"),  # Receita anulada
]

DESPESA_STATUS_CHOICES = [
    ("empenhada", "Empenhada"),
    ("liquidada", "Liquidada"),
    ("paga", "Paga"),
    ("cancelada", "Cancelada"),
]

DESPESA_TIPO_CHOICES = [
    ("despesa_execucao_completa", "Despesa de Execução Completa"),
    ("despesa_pessoal", "Despesa de Pessoal"),
]

RESTO_STATUS_CHOICES = [
    ("inscrito", "Inscrito"),
    ("cancelado", "Cancelado"),
    ("pago", "Pago"),
]

LICITACAO_TIPO_CHOICES = [
    ("dispensa de licitacao", "Dispensa de Licitação"),
    ("inexigibilidade", "Inexigibilidade"),
    ("pregao eletronico", "Pregão Eletrônico"),
    ("concorrencia eletronica", "Concorrência Eletrônica"),
]

FUNDO_MUNICIPAL_STATUS_CHOICES = [
    ("ativo", "Ativo"),
    ("inativo", "Inativo"),
]

# ====== MODELOS ======


class Exercicio(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="exercicios",
    )
    ano = models.IntegerField()
    descricao = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=EXERCICIO_STATUS_CHOICES)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "ano")
        verbose_name = "Exercício"
        verbose_name_plural = "Exercícios"

    def __str__(self):
        return f"{self.cliente.nome} - {self.ano}"


class FundoMunicipal(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="fundos_municipais",
    )
    nome = models.CharField(max_length=255)
    descricao = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=FUNDO_MUNICIPAL_STATUS_CHOICES,
        default="ativo",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fundo Municipal"
        verbose_name_plural = "Fundos Municipais"
        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "nome"],
                name="unique_cliente_nome_ativo",
                # Applies uniqueness only when status is "ativo"
                condition=Q(status="ativo"),
            ),
        ]

    def __str__(self):
        return self.nome


class FonteReceita(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="fontes_receita",
    )
    nome = models.CharField(max_length=255)
    sigla = models.CharField(max_length=10)
    codigo = models.IntegerField(blank=True, null=True)
    descricao = models.TextField(blank=True)
    saldo = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0.00,
    )
    e_propria = models.BooleanField(
        default=True,
        verbose_name="É Própria",
        help_text="Indica se esta fonte de receita é própria",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fonte de Receita"
        verbose_name_plural = "Fontes de Receita"

        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "codigo"],
                name="unique_cliente_codigo",
            ),
            models.UniqueConstraint(
                fields=["cliente", "nome"],
                name="unique_cliente_nome",
            ),
            models.UniqueConstraint(
                fields=["cliente", "sigla"],
                name="unique_cliente_sigla",
            ),
        ]

    def __str__(self):
        return f"{self.sigla} - {self.nome}"


class ContaBancariaFonteReceita(models.Model):
    conta_bancaria = models.ForeignKey(
        "ContaBancaria",
        on_delete=models.CASCADE,
        related_name="relacoes_fontes_receita",
    )
    fonte_receita = models.ForeignKey(
        "FonteReceita",
        on_delete=models.CASCADE,
        related_name="relacoes_contas_bancarias",
    )
    saldo = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0.00,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Relação Conta Bancária - Fonte de Receita"
        verbose_name_plural = "Relações Contas Bancárias - Fontes de Receita"
        unique_together = ["conta_bancaria", "fonte_receita"]

    def __str__(self):
        return f"{self.conta_bancaria} - {self.fonte_receita}"


class ContaBancaria(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="contas_bancarias",
    )
    banco = models.CharField(max_length=255)
    agencia = models.CharField(max_length=255)
    numero_conta = models.CharField(max_length=255)
    descricao = models.TextField(blank=True)
    saldo_atual = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0.00,
    )
    fundo_municipal = models.ForeignKey(
        FundoMunicipal,
        on_delete=models.CASCADE,
        related_name="contas_bancarias",
        blank=True,
        null=True,
    )
    e_receita_vinculada = models.BooleanField(
        default=False,
        verbose_name="É Receita Vinculada",
        help_text="Indica se esta conta é para receita vinculada",
    )
    status = models.CharField(
        max_length=10,
        choices=FUNDO_MUNICIPAL_STATUS_CHOICES,
        default="ativo",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Conta Bancária"
        verbose_name_plural = "Contas Bancárias"

        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "banco", "agencia", "numero_conta"],
                name="unique_cliente_banco_agencia_numeroconta_ativo",
                condition=Q(status="ativo"),
            ),
        ]

    def __str__(self):
        txt = f"{self.banco} - {self.numero_conta}"
        if self.fundo_municipal:
            txt += f" - {self.fundo_municipal}"
        return txt


class Fornecedor(models.Model):
    class RegimeTributacao(models.TextChoices):
        MEI = (
            "MEI",
            _("MEI"),
        )
        SIMPLES_NACIONAL = "SIN", _("Simples Nacional")
        OUTROS = "OUT", _("Outros")

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="fornecedores",
    )
    nome = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=30, blank=True, default="")
    email = models.EmailField(blank=True)
    telefone = models.CharField(max_length=30, blank=True)
    regime_tributacao = models.CharField(
        max_length=10,
        choices=RegimeTributacao,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    cpf = models.CharField(max_length=30, blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "cnpj"],
                name="unique_fornecedor_cliente_cnpj",
                condition=~Q(cnpj=""),
            ),
            models.UniqueConstraint(
                fields=["cliente", "cpf"],
                name="unique_fornecedor_cliente_cpf",
                condition=~Q(cpf=""),
            ),
        ]
        verbose_name = "Fornecedor"
        verbose_name_plural = "Fornecedores"

    def __str__(self):
        return self.nome


class Contrato(models.Model):
    class Status(models.TextChoices):
        ATIVO = (
            "ATV",
            _("Ativo"),
        )
        PAGO = "PAG", _("Pago")
        FINALIZADO = "FIN", _("Finalizado")
        CANCELADO = "CAN", _("Cancelado")

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="contratos",
    )
    fornecedor = models.ForeignKey(
        Fornecedor,
        on_delete=models.CASCADE,
        related_name="contratos",
    )
    descricao = models.TextField()
    valor_total = models.DecimalField(max_digits=15, decimal_places=2)
    total_pago = models.DecimalField(max_digits=15, decimal_places=2)
    data_inicio = models.DateField()
    data_fim = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.ATIVO,
    )
    tipo_licitacao = models.CharField(
        max_length=255,
        choices=LICITACAO_TIPO_CHOICES,
    )
    numero_licitatorio = models.CharField(max_length=255)
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="contratos",
    )
    numero_administrativo = models.CharField(max_length=255)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    e_ata = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "exercicio", "fornecedor", "descricao"],
                name="unique_cliente_exercicio_fornecedor_descricao",
            ),
            models.UniqueConstraint(
                fields=[
                    "cliente",
                    "exercicio",
                    "tipo_licitacao",
                    "numero_licitatorio",
                ],
                name=(
                    "unique_cliente_exercicio_tipolicitacao_numerolicitatorio"
                ),
            ),
        ]
        verbose_name = "Contrato"
        verbose_name_plural = "Contratos"

    def __str__(self):
        return (
            f"{self.get_tipo_licitacao_display()} "
            f"{self.numero_licitatorio}/{self.exercicio.ano}"
        )

    def get_e_ata_display(self):
        return "Sim" if self.e_ata else "Não"


class ContratoAnexo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.CASCADE,
        related_name="anexos",
    )
    arquivo = models.ForeignKey(Arquivo, on_delete=models.CASCADE)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "contrato", "arquivo")
        verbose_name = "Anexo do Contrato"
        verbose_name_plural = "Anexos do Contrato"

    def __str__(self):
        return (
            f"Anexo para {self.contrato.descricao} - "
            f"{self.arquivo.nome_original}"
        )


class AditivoContrato(models.Model):
    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.CASCADE,
        related_name="aditivos",
    )
    data_inicio_anterior = models.DateField(
        verbose_name="Data Início Anterior",
    )
    data_fim_anterior = models.DateField(verbose_name="Data Fim Anterior")
    nova_data_inicio = models.DateField(verbose_name="Nova Data de Início")
    nova_data_fim = models.DateField(verbose_name="Nova Data de Fim")
    arquivo_aditivo_assinado = models.ForeignKey(
        Arquivo,
        on_delete=models.CASCADE,
        related_name="aditivos_assinados",
    )
    arquivo_publicacao = models.ForeignKey(
        Arquivo,
        on_delete=models.CASCADE,
        related_name="aditivos_publicados",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Aditivo do Contrato {self.contrato.id}"

    @override
    def save(self, *args, **kwargs):
        with transaction.atomic():
            if not self.pk:
                self.data_inicio_anterior = self.contrato.data_inicio
                self.data_fim_anterior = self.contrato.data_fim
                self.contrato.data_inicio = self.nova_data_inicio
                self.contrato.data_fim = self.nova_data_fim
                self.contrato.save()
            super().save(*args, **kwargs)


class EmentarioDespesa(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="ementario_despesa",
    )
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="ementario_despesa",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "exercicio")
        verbose_name = "Ementário de Despesa"
        verbose_name_plural = "Ementários de Despesa"

    def __str__(self):
        return f"{self.cliente.nome} - {self.exercicio}"


class EmentarioDespesaItem(models.Model):
    ementario = models.ForeignKey(
        EmentarioDespesa,
        on_delete=models.CASCADE,
        related_name="itens",
    )
    codigo = models.CharField(max_length=20)
    especificacao = models.CharField(max_length=255)
    codigo_superior = models.CharField(max_length=20, blank=True)
    escrituracao = models.CharField(max_length=50, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("ementario", "codigo")
        verbose_name = "Item de Ementário de Despesa"
        verbose_name_plural = "Itens de Ementário de Despesa"

    def __str__(self):
        return (
            f"{self.ementario.exercicio.ano} - {self.codigo} - "
            f"{self.especificacao}"
        )


class TransacaoFinanceira(models.Model):
    """Transação financeira, que pode ser uma entrada ou saída de recursos."""

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="transacoes_financeiras",
    )
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="transacoes",
    )
    conta_bancaria = models.ForeignKey(
        ContaBancaria,
        on_delete=models.CASCADE,
        related_name="transacoes",
    )
    fonte = models.ForeignKey(
        FonteReceita,
        on_delete=models.CASCADE,
        related_name="transacoes",
        null=True,
    )
    tipo = models.CharField(max_length=10, choices=TRANSACAO_TIPO_CHOICES)
    descricao = models.TextField()
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    data_transacao = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=TRANSACAO_STATUS_CHOICES,
        default="realizado",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Transação Financeira"
        verbose_name_plural = "Transações Financeiras"

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.valor}"


class TransferenciaBancaria(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="transferencias_bancarias",
    )
    transacao_saida = models.ForeignKey(
        TransacaoFinanceira,
        on_delete=models.CASCADE,
        related_name="transferencias_saida",
    )
    transacao_entrada = models.ForeignKey(
        TransacaoFinanceira,
        on_delete=models.CASCADE,
        related_name="transferencias_entrada",
    )
    descricao = models.TextField()
    data_transferencia = models.DateField()
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(
        max_length=10,
        choices=TRANSACAO_STATUS_CHOICES,
        default="pendente",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Transferência de {self.valor}"


class Receita(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="receitas",
    )
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="receitas",
    )
    fonte = models.ForeignKey(
        FonteReceita,
        on_delete=models.CASCADE,
        related_name="receitas",
    )
    transacao = models.ForeignKey(
        TransacaoFinanceira,
        on_delete=models.CASCADE,
        related_name="receitas",
        null=True,
    )
    descricao = models.TextField(blank=True)
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    data_recebimento = models.DateField()
    status = models.CharField(
        max_length=15,
        choices=RECEITA_STATUS_CHOICES,
        default="arrecadada",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Receita: {self.valor}"


class Despesa(models.Model):
    class Status(models.TextChoices):
        NAO_PROCESSADA = (
            "NPR",
            _("Não Processada"),
        )  # Obrigação não foi reconhecida
        PROCESSADA = "PRO", _("Processada")  # Obrigação foi reconhecida
        PAGA = "PAG", _("Paga")  # Totalmente quitada
        CANCELADA = "CAN", _("Cancelada")  # Anulada e sem efeito

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="despesas",
    )
    descricao = models.TextField()
    valor_total = models.DecimalField(max_digits=15, decimal_places=2)
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="despesas",
    )
    fornecedor = models.ForeignKey(
        Fornecedor,
        on_delete=models.CASCADE,
        related_name="despesas",
        blank=True,
        null=True,
    )
    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="despesas",
    )
    categoria = models.ForeignKey(
        EmentarioDespesaItem,
        on_delete=models.CASCADE,
        related_name="despesas",
    )
    tipo_despesa = models.CharField(
        max_length=30,
        choices=DESPESA_TIPO_CHOICES,
        default="despesa_execucao_completa",
        verbose_name="Tipo de Despesa",
        help_text="Tipo da despesa que determina o fluxo de processamento",
    )
    status = models.CharField(
        max_length=10,
        choices=Status,  # type: ignore noqa: PGH003
        default=Status.NAO_PROCESSADA,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Despesa"
        verbose_name_plural = "Despesas"

    def __str__(self):
        return (
            f"Despesa {self.id} - {self.descricao} - "
            f"{self.get_status_display()}"
        )


class DespesaAnexo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    despesa = models.ForeignKey(
        Despesa,
        on_delete=models.CASCADE,
        related_name="anexos",
    )
    arquivo = models.ForeignKey(Arquivo, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=DOCUMENTO_TIPO_CHOICES)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "despesa", "arquivo")
        verbose_name = "Anexo da Despesa"
        verbose_name_plural = "Anexos da Despesa"

    def __str__(self):
        return (
            f'Anexo {self.arquivo.nome_original} para despesa "{self.despesa}"'
        )


class DespesaFuncionario(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
    )
    despesa = models.ForeignKey(
        Despesa,
        on_delete=models.CASCADE,
        related_name="funcionarios_vinculados",
    )
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        related_name="despesas_vinculadas",
    )
    valor_vinculado = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Valor Vinculado",
        help_text="Valor da despesa vinculado a este funcionário",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Vínculo Despesa-Funcionário"
        verbose_name_plural = "Vínculos Despesa-Funcionário"
        unique_together = ("cliente", "despesa", "funcionario")

    def __str__(self):
        return (
            f"{self.despesa} - {self.funcionario} - R$ {self.valor_vinculado}"
        )


class Empenho(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="empenhos",
    )
    despesa = models.ForeignKey(
        Despesa,
        on_delete=models.CASCADE,
        related_name="empenhos",
    )
    codigo = models.CharField(
        max_length=50,
        verbose_name="Código do Empenho",
        help_text="Código identificador do empenho",
        default="",
    )
    valor_empenhado = models.DecimalField(max_digits=15, decimal_places=2)
    data_empenho = models.DateField()
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="empenhos",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Empenho"
        verbose_name_plural = "Empenhos"

    def __str__(self):
        return f"Empenho {self.codigo} - R$ {self.valor_empenhado}"

    @property
    def documento_fiscal(self):
        try:
            return EmpenhoDocumentoFiscal.objects.get(
                empenho=self,
            ).documento_fiscal
        except EmpenhoDocumentoFiscal.DoesNotExist:
            return None


class EmpenhoDocumentoFiscal(models.Model):
    empenho = models.OneToOneField(
        Empenho,
        on_delete=models.CASCADE,
        related_name="empenho_documento_fiscal",
    )
    documento_fiscal = models.OneToOneField(
        DocumentoFiscal,
        on_delete=models.CASCADE,
    )

    class Meta:
        verbose_name = "Documento Fiscal do Empenho"
        verbose_name_plural = "Documentos Fiscais do Empenho"

    def __str__(self) -> str:
        return (
            f"Empenho {self.empenho.pk} - Documento Fiscal "
            f"{self.documento_fiscal.pk}"
        )


class Liquidacao(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="liquidacoes",
    )
    despesa = models.ForeignKey(
        Despesa,
        on_delete=models.CASCADE,
        related_name="liquidacoes",
    )
    empenho = models.ForeignKey(
        Empenho,
        on_delete=models.CASCADE,
        related_name="liquidacoes",
    )
    codigo = models.CharField(
        max_length=50,
        verbose_name="Código da Liquidação",
        help_text="Código identificador da liquidação",
        default="",
    )
    valor_liquidado = models.DecimalField(max_digits=15, decimal_places=2)
    data_liquidacao = models.DateField(default=now)
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="liquidacoes",
    )
    tomador = models.ForeignKey(
        FundoMunicipal,
        on_delete=models.CASCADE,
        related_name="liquidacoes",
        blank=True,
        null=True,
    )
    e_investimento = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Liquidação"
        verbose_name_plural = "Liquidações"

    def __str__(self):
        return (
            f"Liquidação {self.codigo} - {self.despesa.descricao} - "
            f"R$ {self.valor_liquidado}"
        )


class LiquidacaoAnexo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    liquidacao = models.ForeignKey(
        Liquidacao,
        on_delete=models.CASCADE,
        related_name="anexos",
    )
    arquivo = models.ForeignKey(Arquivo, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=DOCUMENTO_TIPO_CHOICES)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "liquidacao", "arquivo")
        verbose_name = "Anexo da Liquidação"
        verbose_name_plural = "Anexos da Liquidação"

    def __str__(self):
        return f"Anexo para {self.liquidacao} - {self.arquivo.nome_original}"


class Pagamento(models.Model):
    """Pagamento da despesa, gerando uma transação financeira de saída."""

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="pagamentos",
    )
    despesa = models.ForeignKey(
        Despesa,
        on_delete=models.CASCADE,
        related_name="pagamentos",
    )
    liquidacao = models.ForeignKey(
        Liquidacao,
        on_delete=models.CASCADE,
        related_name="pagamentos",
    )
    transacoes = models.ManyToManyField(
        TransacaoFinanceira,
        related_name="pagamentos",
        blank=True,
    )
    valor_pago = models.DecimalField(max_digits=15, decimal_places=2)
    valor_retido = models.DecimalField(max_digits=15, decimal_places=2)
    data_pagamento = models.DateField(default=now)
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="pagamentos",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pagamento"
        verbose_name_plural = "Pagamentos"

    def __str__(self):
        return (
            f"Pagamento {self.id} - {self.despesa.descricao} - R$ "
            f"{self.valor_pago}"
        )


class RestoAPagar(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="restos_a_pagar",
    )
    despesa = models.ForeignKey(
        Despesa,
        on_delete=models.CASCADE,
        related_name="restos_a_pagar",
    )
    exercicio_origem = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="restos_origem",
    )
    exercicio_inscricao = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="restos_inscricao",
    )
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(
        max_length=10,
        choices=RESTO_STATUS_CHOICES,
        default="inscrito",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Resto a Pagar: {self.valor} - {self.get_status_display()}"


class ReceitaAnexo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    receita = models.ForeignKey(
        Receita,
        on_delete=models.CASCADE,
        related_name="anexos",
    )
    arquivo = models.ForeignKey(Arquivo, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=DOCUMENTO_TIPO_CHOICES)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "receita", "arquivo")
        verbose_name = "Anexo da Receita"
        verbose_name_plural = "Anexos da Receita"

    def __str__(self):
        return f"Anexo para {self.receita} - {self.arquivo.nome_original}"


class IndiceMinimoInvestimentoReceita(models.Model):
    """Configura o índice mínimo de investimento sobre receita
    exigido para um Fundo Municipal em um determinado exercício.

    Exemplo de uso:
      - Para o FundoMunicipal de nome "SAÚDE", o percentual mínimo deve ser
      15.00
      - Para o FundoMunicipal de nome "EDUCAÇÃO", o percentual mínimo deve ser
      25.00
    """

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="indices_minimos_investimento_receita",
    )
    fundo = models.ForeignKey(
        FundoMunicipal,
        on_delete=models.CASCADE,
        related_name="indices_minimos_investimento_receita",
    )
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="indices_minimos_investimento_receita",
    )
    percentual = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Índice Mínimo de Investimento sobre Receita"
        verbose_name_plural = "Índices Mínimos de Investimento sobre Receita"
        unique_together = (("cliente", "fundo", "exercicio"),)

    def __str__(self):
        return (
            f"{self.fundo.nome} - {self.percentual}% "
            f"no exercício {self.exercicio}"
        )


class IndiceMinimoInvestimentoFundo(models.Model):
    """
    Configura o índice mínimo de investimento sobre verba de fundo
    em um determinado exercício.
    """

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="indices_minimos_investimento_fundo",
    )
    fundo = models.ForeignKey(
        FundoMunicipal,
        on_delete=models.CASCADE,
        related_name="indices_minimos_investimento_fundo",
    )
    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.CASCADE,
        related_name="indices_minimos_investimento_fundo",
    )
    percentual = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )
    nome = models.CharField(max_length=100)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Índice Mínimo de Investimento sobre Fundo Municipal"
        verbose_name_plural = (
            "Índices Mínimos de Investimento sobre Fundo Municipal"
        )
        unique_together = (("cliente", "fundo", "exercicio"),)

    def __str__(self):
        return (
            f"{self.fundo.nome} - {self.percentual}% "
            f"no exercício {self.exercicio}"
        )


class PagamentoAnexo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    pagamento = models.ForeignKey(
        Pagamento,
        on_delete=models.CASCADE,
        related_name="anexos",
    )
    arquivo = models.ForeignKey(Arquivo, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=DOCUMENTO_TIPO_CHOICES)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "pagamento", "arquivo")
        verbose_name = "Anexo do Pagamento"
        verbose_name_plural = "Anexos do Pagamento"

    def __str__(self):
        return f"Anexo para {self.pagamento} - {self.arquivo.nome_original}"


class TipoRetencaoFonte(models.Model):
    STATUS_CHOICES = [
        ("ativo", "Ativo"),
        ("inativo", "Inativo"),
    ]

    ESFERA_CHOICES = [
        ("federal", "Federal"),
        ("estadual", "Estadual"),
        ("municipal", "Municipal"),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="tipos_retencao_fonte",
    )
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    percentual = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
    )
    esfera = models.CharField(
        max_length=10,
        choices=ESFERA_CHOICES,
        blank=True,
        default="",
    )
    conta_bancaria_destino = models.ForeignKey(
        ContaBancaria,
        on_delete=models.CASCADE,
        related_name="tipos_retencao_fonte_destino",
        verbose_name="Conta Bancária de Destino",
        help_text="Conta bancária para onde será direcionado o valor retido",
    )
    fonte_receita_destino = models.ForeignKey(
        FonteReceita,
        on_delete=models.CASCADE,
        related_name="tipos_retencao_fonte",
        null=True,
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="ativo",
    )

    def __str__(self):
        return self.nome


class RetencaoFonte(models.Model):
    STATUS_CHOICES = [
        ("aberto", "Aberto"),
        ("pago", "Pago"),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
    )
    liquidacao = models.ForeignKey(
        Liquidacao,
        on_delete=models.CASCADE,
    )
    tipo = models.ForeignKey(
        TipoRetencaoFonte,
        on_delete=models.CASCADE,
    )
    percentual = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="aberto",
    )

    def __str__(self) -> str:
        return f"{self.cliente} - {self.tipo} - {self.percentual}"


class IndiceMinimoInvestimentoDespesa(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
    )
    despesa = models.ForeignKey(
        EmentarioDespesaItem,
        on_delete=models.CASCADE,
    )
    conta = models.ForeignKey(
        ContaBancaria,
        on_delete=models.CASCADE,
    )
    percentual = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )
    nome = models.CharField(max_length=100)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Índice Mínimo de Investimento sobre Tipo de Despesa"
        verbose_name_plural = (
            "Índices Mínimos de Investimento sobre Tipo de Despesa"
        )
        unique_together = (("cliente", "despesa", "conta", "nome"),)

    def __str__(self):
        return f"{self.conta} - {self.percentual}%"


class RetencaoFonteTransacaoFinanceira(models.Model):
    """Controle de transações financeiras originadas por retenção."""

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
    )
    retencao = models.ForeignKey(
        RetencaoFonte,
        on_delete=models.CASCADE,
        related_name="transacoes",
    )
    transacao = models.ForeignKey(
        TransacaoFinanceira,
        on_delete=models.CASCADE,
        related_name="retencoes_fonte",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Transação de Retenção na Fonte"
        verbose_name_plural = "Transações de Retenção na Fonte"
        unique_together = ("retencao", "transacao")

    def __str__(self) -> str:
        return f"Transação {self.transacao.id} - Retenção {self.retencao.id}"
