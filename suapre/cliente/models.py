from django.contrib.auth import get_user_model
from django.db import models


class Cliente(models.Model):
    nome = models.CharField(max_length=255, unique=True)
    subdominio = models.CharField(max_length=255, unique=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nome} - {self.subdominio} - {self.ativo}"


class UsuarioCliente(models.Model):
    usuario = models.OneToOneField(
        get_user_model(),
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
