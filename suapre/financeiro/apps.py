from django.apps import AppConfig


class FinanceiroConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "suapre.financeiro"

    def ready(self):
        from . import signals  # noqa: F401
