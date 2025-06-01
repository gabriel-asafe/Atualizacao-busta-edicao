from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import CharField
from django.urls import reverse

from suapre.cliente.models import Cliente
from suapre.financeiro.models import FundoMunicipal


class User(AbstractUser):
    primeiro_acesso = models.BooleanField(default=True)

    def get_absolute_url(self):
        return reverse("usuario:detail", kwargs={"username": self.username})

    @property
    def cliente(self) -> Cliente | None:
        obj = getattr(self, "usuario_cliente", None)
        if obj:
            return obj.cliente
        return None


class UsuarioCliente(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="usuarios",
    )
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="usuario_cliente",
    )
    nome = CharField("Nome", blank=True, max_length=255)
    cpf = models.CharField(verbose_name="CPF", max_length=14)
    data_nascimento = models.DateField(
        blank=True,
        null=True,
        verbose_name="Data de nascimento",
    )
    fundo = models.ForeignKey(
        FundoMunicipal,
        on_delete=models.CASCADE,
        related_name="usuarios",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "Usuário do Cliente"
        verbose_name_plural = "Usuários do Cliente"

        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "cpf"],
                name="unique_cliente_cpf",
            ),
            models.UniqueConstraint(
                fields=["cliente", "usuario"],
                name="unique_cliente_usuario",
            ),
        ]

    def __str__(self) -> str:
        return self.nome
