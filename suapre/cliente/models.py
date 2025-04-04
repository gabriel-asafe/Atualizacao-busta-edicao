from django.db import models
from django.utils.text import slugify


class Modulo(models.Model):
    nome = models.CharField(max_length=255, unique=True)
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class Cliente(models.Model):
    nome = models.CharField(max_length=255, unique=True)
    municipio = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    ativo = models.BooleanField(default=True)
    modulos = models.ManyToManyField(
        Modulo,
        through="ClienteModulo",
        related_name="clientes",
    )

    def __str__(self):
        return f"{self.nome} - {self.municipio}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)


class ClienteModulo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    modulo = models.ForeignKey(Modulo, on_delete=models.CASCADE)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("cliente", "modulo")
        verbose_name = "Módulo do Cliente"
        verbose_name_plural = "Módulos dos Clientes"

    def __str__(self):
        return f"{self.cliente.nome} - {self.modulo.nome}"
