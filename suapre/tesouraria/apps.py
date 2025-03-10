from django.apps import AppConfig


class TesourariaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "suapre.tesouraria"

    def ready(self):
        import tesouraria.signals  # noqa: F401
