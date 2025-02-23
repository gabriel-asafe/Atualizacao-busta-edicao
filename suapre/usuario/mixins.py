from django.conf import settings
from django.contrib.auth.mixins import UserPassesTestMixin
from django.http import HttpResponseRedirect


class AnonymousRequiredMixin(UserPassesTestMixin):
    """
    Permite acesso apenas a usuários não autenticados.
    """

    def test_func(self):
        return not self.request.user.is_authenticated

    def handle_no_permission(self):
        return HttpResponseRedirect(settings.LOGIN_REDIRECT_URL)
