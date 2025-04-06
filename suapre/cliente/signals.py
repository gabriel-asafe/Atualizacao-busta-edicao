from django.apps import apps
from django.db.models.signals import post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def ensure_default_modules(sender, **kwargs):
    Modulo = apps.get_model("cliente", "Modulo")

    default_modules = [
        {
            "nome": "Financeiro",
            "descricao": "Módulo de gestão financeira",
            "ativo": True,
        },
        {
            "nome": "Ouvidoria",
            "descricao": "Módulo de ouvidoria",
            "ativo": True,
        },
    ]

    for module_data in default_modules:
        Modulo.objects.get_or_create(
            nome=module_data["nome"],
            defaults=module_data,
        )
