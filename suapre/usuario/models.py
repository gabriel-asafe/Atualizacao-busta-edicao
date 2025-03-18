from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import CharField
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from suapre.cliente.models import Cliente


class User(AbstractUser):
    name = CharField(_("Name of User"), blank=True, max_length=255)

    def get_absolute_url(self):
        return reverse("usuario:detail", kwargs={"username": self.username})

    @property
    def cliente(self) -> Cliente | None:
        usuario_cliente = getattr(self, "usuario_cliente", None)
        if usuario_cliente:
            return usuario_cliente.cliente
        return None


class UsuarioCliente(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="usuario_cliente",
    )
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("usuario", "cliente")
        verbose_name = "Usuário de cliente"
        verbose_name_plural = "Usuários de clientes"

    def __str__(self):
        return f"{self.usuario.username} - {self.cliente.nome}"
