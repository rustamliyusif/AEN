from django.apps import AppConfig
from django.db.models.signals import post_migrate
from django.utils.translation import gettext_lazy as _

EDITOR_PERMISSIONS = {
    'opportunity': ('add', 'change', 'delete', 'view'),
    'feedback': ('view', 'delete'),
    'visit': ('view',),
}


def ensure_editor_group(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission

    group, _created = Group.objects.get_or_create(name='Editors')
    codenames = [f'{action}_{model}' for model, actions in EDITOR_PERMISSIONS.items() for action in actions]
    perms = Permission.objects.filter(content_type__app_label='core', codename__in=codenames)
    group.permissions.set(perms)


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = _("Site content")

    def ready(self):
        post_migrate.connect(ensure_editor_group, sender=self)
