from django.urls import path

from suapre.usuario.views import AcessarView
from suapre.usuario.views import AgenteCreateView
from suapre.usuario.views import AgenteListView
from suapre.usuario.views import ChangePasswordView
from suapre.usuario.views import ChangeUsernameView
from suapre.usuario.views import SairView
from suapre.usuario.views import UserDetailView
from suapre.usuario.views import UserRedirectView

app_name = "usuario"
urlpatterns = [
    path("redirect/", view=UserRedirectView.as_view(), name="redirecionar"),
    path("acessar/", view=AcessarView.as_view(), name="acessar"),
    path("", view=UserDetailView.as_view(), name="detail"),
    path("sair/", view=SairView.as_view(), name="sair"),
    path(
        "alterar-senha/",
        view=ChangePasswordView.as_view(),
        name="change_password",
    ),
    path(
        "agentes/novo",
        view=AgenteCreateView.as_view(),
        name="agente_create",
    ),
    path("agentes/", AgenteListView.as_view(), name="agente_list"),
    path(
        "alterar-usuario/",
        ChangeUsernameView.as_view(),
        name="change_username",
    ),
]
