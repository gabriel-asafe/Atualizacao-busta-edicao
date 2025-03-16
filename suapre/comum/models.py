import uuid
from typing import override

from django.db import models
from django.utils.timezone import now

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
