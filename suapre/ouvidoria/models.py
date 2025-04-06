from django.db import models


class Denuncia(models.Model):
    nome_denunciante = models.CharField(
        "Nome do denunciante",
        max_length=255,
        blank=True,
    )
    municipio_ocorrido = models.CharField("Município", max_length=255)
    tipo_denuncia = models.CharField("Tipo de denúncia", max_length=100)
    tipo_crime_ambiental = models.CharField(
        "Tipo de crime ambiental",
        max_length=100,
    )
    data_ocorrido = models.DateField("Data do ocorrido")
    hora_ocorrido = models.TimeField("Hora do ocorrido", blank=True, null=True)
    descricao = models.TextField("Descrição do ocorrido")
    localizacao_ocorrido = models.CharField(
        "Localização (bairro e rua)",
        max_length=255,
    )
    tem_foto = models.BooleanField("Possui foto", default=False)
    numero_denunciante = models.CharField(
        "Número do Denunciante",
        max_length=50,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Denúncia"
        verbose_name_plural = "Denúncias"

    def __str__(self):
        nome = (
            "Anônimo" if not self.nome_denunciante else self.nome_denunciante
        )
        return f"Denúncia em {self.municipio_ocorrido} por {nome}"
