import logging

from django.contrib.auth.models import Group
from django.contrib.auth.models import Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from .enums import GroupEnum
from .permissions import GROUP_PERMISSIONS

logger = logging.getLogger(__name__)


@receiver(post_migrate)
def create_groups_and_assign_permissions(sender, **kwargs):
    logger.info("Criando grupos e permissões...")

    # Cache all permissions for efficient lookup
    all_permissions = Permission.objects.all().select_related("content_type")
    permission_lookup = {
        (perm.content_type.app_label, perm.codename): perm
        for perm in all_permissions
    }

    # Iterate over all groups
    for group_enum in GroupEnum:
        group_name = group_enum.value
        group, created = Group.objects.get_or_create(name=group_name)

        if created:
            logger.info("Grupo criado: %s", group_name)
        else:
            logger.info("Grupo já existe: %s", group_name)

        # Get permission list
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

            group.permissions.add(permission)
            logger.info(
                "Permissão '%s' atribuída para grupo '%s'",
                perm_codename,
                group_name,
            )

    logger.info("Criação de grupos e permissões foi concluída")
