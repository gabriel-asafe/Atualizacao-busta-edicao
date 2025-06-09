import logging

from django.contrib.auth.models import Group
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand

from suapre.usuario.enums import GroupEnum
from suapre.usuario.permissions import GROUP_PERMISSIONS

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Cria os grupos com as permissões definidas"

    def handle(self, *args, **options):
        self.stdout.write("Criando grupos com permissões...")

        all_permissions = Permission.objects.select_related(
            "content_type",
        ).all()
        permission_lookup = {
            (perm.content_type.app_label, perm.codename): perm
            for perm in all_permissions
        }

        for group_enum in GroupEnum:
            group_name = group_enum.value
            group, created = Group.objects.get_or_create(name=group_name)

            if created:
                logger.debug("Grupo criado: %s", group_name)
            else:
                logger.debug("Grupo já existe: %s", group_name)

            # Coleta as permissões que devem existir para este grupo
            expected_permissions = set()
            perms = GROUP_PERMISSIONS.get(group_name, [])

            for app_label, perm_codename in perms:
                perm_key = (app_label, perm_codename)
                permission = permission_lookup.get(perm_key)

                if not permission:
                    logger.warning(
                        "Permissão '%s.%s' não encontrada",
                        app_label,
                        perm_codename,
                    )
                    continue

                expected_permissions.add(permission)

            # Remove permissões que não estão mais definidas
            current_permissions = set(group.permissions.all())
            permissions_to_remove = current_permissions - expected_permissions

            for permission in permissions_to_remove:
                group.permissions.remove(permission)
                logger.debug(
                    "Permissão '%s' removida do grupo '%s'",
                    permission.codename,
                    group_name,
                )

            # Adiciona permissões que faltam
            permissions_to_add = expected_permissions - current_permissions

            for permission in permissions_to_add:
                group.permissions.add(permission)
                logger.debug(
                    "Permissão '%s' atribuída ao grupo '%s'",
                    permission.codename,
                    group_name,
                )

        self.stdout.write(
            self.style.SUCCESS(
                "Criação de grupos com permissões foi concluída.",
            ),
        )
