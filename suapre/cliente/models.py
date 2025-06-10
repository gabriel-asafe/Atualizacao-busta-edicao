from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


class Modulo(models.Model):
    nome = models.CharField(max_length=255, unique=True)
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class Cliente(models.Model):
    TIPO_CHOICES = [
        ("prefeitura", "Prefeitura"),
        ("camara", "Câmara"),
        ("consorcio", "Consórcio"),
    ]

    nome = models.CharField(max_length=255, unique=True)
    municipio = models.CharField(max_length=255, blank=True, default="")
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        default="prefeitura",
    )
    logo = models.ImageField(
        upload_to="clientes/logos/",
        null=True,
        blank=True,
    )
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    ativo = models.BooleanField(default=True)
    modulos = models.ManyToManyField(
        Modulo,
        through="ClienteModulo",
        related_name="clientes",
    )

    def __str__(self):
        if self.tipo == "consorcio":
            return self.nome
        return f"{self.nome} - {self.municipio}"

    def save(self, *args, **kwargs):
        self.clean()
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)

    def clean(self):
        if self.tipo == "consorcio" and self.municipio:
            msg = "Consórcios não devem ter município preenchido"
            raise ValidationError(msg)
        if self.tipo != "consorcio" and not self.municipio:
            msg = "Prefeituras e Câmaras devem ter município preenchido"
            raise ValidationError(msg)
        super().clean()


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
