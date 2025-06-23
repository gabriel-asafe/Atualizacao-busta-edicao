import uuid
from typing import override

from django.db import models
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _

from suapre.cliente.models import Cliente


class Arquivo(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="arquivos",
    )
    nome_original = models.CharField(max_length=255)
    arquivo = models.FileField(upload_to="arquivos/")
    descricao = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome_original

    @override
    def save(self, *args, **kwargs):
        if self.arquivo and not self.nome_original:
            self.nome_original = self.arquivo.name
            self.arquivo.name = self.generate_filename()
        super().save(*args, **kwargs)

    def generate_filename(self):
        """
        Gera um nome de arquivo único sem se preocupar com a extensão.
        Formato: {cliente_id}_{timestamp}_{uuid}
        """
        cliente_id = self.cliente.id if self.cliente else "0"
        timestamp = now().strftime("%Y%m%d%H%M%S")
        random_uuid = uuid.uuid4().hex[:8]
        return f"{cliente_id}_{timestamp}_{random_uuid}"


class DocumentoFiscal(models.Model):
    class Tipo(models.TextChoices):
        NFE = "nfe", _("Nota Fiscal Eletrônica")
        NFS = "nfs", _("Nota Fiscal de Serviço")
        CTE = "cte", _("Conhecimento de Transporte Eletrônico")

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=Tipo)
    chave = models.CharField(
        "Chave de Acesso",
        max_length=60,
        blank=True,
        default="",
    )
    valor = models.DecimalField(
        "Valor do Documento",
        max_digits=15,
        decimal_places=2,
    )
    arquivo = models.ForeignKey(
        Arquivo,
        on_delete=models.CASCADE,
        help_text="Arquivo anexo (PDF, XML etc.)",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    numero = models.CharField(
        "Número",
        max_length=60,
        default="",
    )

    class Meta:
        verbose_name = "Documento Fiscal"
        verbose_name_plural = "Documentos Fiscais"

    def __str__(self):
        return f"{self.tipo} {self.chave}"


class Funcionario(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="funcionarios",
    )
    nome = models.CharField(max_length=255)
    cpf = models.CharField(max_length=14, blank=True, default="")
    matricula = models.CharField(max_length=50, blank=True, default="")
    cargo = models.CharField(max_length=255, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    telefone = models.CharField(max_length=30, blank=True, default="")
    data_admissao = models.DateField(blank=True, null=True)
    data_demissao = models.DateField(blank=True, null=True)
    status = models.CharField(
        max_length=10,
        choices=[
            ("ativo", "Ativo"),
            ("inativo", "Inativo"),
        ],
        default="ativo",
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Funcionário"
        verbose_name_plural = "Funcionários"
        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "matricula"],
                name="unique_funcionario_cliente_matricula",
                condition=~models.Q(matricula=""),
            ),
        ]

    def __str__(self):
        return f"{self.nome}"
