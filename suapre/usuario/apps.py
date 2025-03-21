from django.apps import AppConfig


class UsuarioConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "suapre.usuario"
    verbose_name = "Usuário"

    def ready(self) -> None:
        from . import signals  # noqa: F401
