from django.urls import path

from .views import webhook_view

app_name = "ouvidoria"
urlpatterns = [
    path(
        "webhook/",
        webhook_view,
        name="webhook",
    ),
]
