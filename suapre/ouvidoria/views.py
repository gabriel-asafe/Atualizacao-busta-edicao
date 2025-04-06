import json
import logging
from datetime import datetime

import httpx
import pytz
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from suapre.cliente.models import Cliente

from .menus import MENU_STRUCTURE
from .models import Denuncia

logger = logging.getLogger(__name__)


def get_menu_text(menu_id):
    """Gera texto para menus com opções."""
    menu = MENU_STRUCTURE.get(menu_id)
    if not menu:
        return "Menu não encontrado."

    text = menu.get("title", "") + "\n\n"
    for key, option in menu.get("options", {}).items():
        text += f"{key}. {option['text']}\n"
    return text.strip()


def send_whatsapp_message(to_number, text):
    url = (
        f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/"
        f"{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": text},
    }
    response = httpx.post(url, headers=headers, json=payload)
    logger.info(
        "WhatsApp response: %s - %s",
        response.status_code,
        response.text,
    )


def check_municipio_valido(nome):
    return Cliente.objects.filter(
        ativo=True,
        municipio__iexact=nome,
        modulos__nome__iexact="Ouvidoria",
    ).exists()


@csrf_exempt
@require_http_methods(["GET", "POST"])
def webhook_view(request):  # noqa: PLR0912,C901,PLR0915
    if request.method == "GET":
        verify_token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")
        if verify_token == settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN:
            return HttpResponse(challenge)
        return HttpResponse("Token de verificação inválido", status=403)

    try:
        data = json.loads(request.body)

        changes = data.get("entry", [])[0].get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])
        contacts = value.get("contacts", [])

        if not messages or not contacts:
            return HttpResponse("No message to process", status=200)

        msg = messages[0]
        contact = contacts[0]
        sender = contact.get("wa_id")
        message_type = msg.get("type")

        message_text = (
            msg.get("text", {}).get("body", "").strip()
            if message_type == "text"
            else ""
        )

        # Cache
        cache_key = f"whatsapp_state_{sender}"
        state = cache.get(cache_key, {"menu": "main", "form": {}})

        form = state.setdefault("form", {})

        menu_id = state.get("menu", "main")
        menu = MENU_STRUCTURE.get(menu_id, {})

        next_menu = None
        response_text = ""

        if message_text.isdigit():
            option = menu.get("options", {}).get(message_text)
            if option:
                next_menu = option.get("next_menu")
                if "tipo_" in menu_id:
                    form[menu_id] = option.get("text")
            else:
                response_text = "Por favor, escolha uma opção válida.\n"
        elif "input" in menu:
            if menu_id == "municipio" and not check_municipio_valido(
                message_text,
            ):
                response_text = (
                    "Infelizmente, não atendemos esse município.\n"
                    "Contudo, agradecemos pela preferência!\n\n"
                )
                next_menu = "main"
            else:
                form[menu_id] = message_text
                next_menu = menu["next_menu"]
        elif "title" in menu:
            response_text = get_menu_text(menu_id)

        if next_menu:
            n = MENU_STRUCTURE.get(next_menu, {})
            state["menu"] = next_menu
            if "title" in n:
                response_text += get_menu_text(next_menu)
            elif "input" in n:
                response_text += n["input"]

            if next_menu == "finaliza_denuncia":
                tz = pytz.timezone(settings.TIME_ZONE)
                Denuncia.objects.create(
                    nome_denunciante=form.get("nome", "Anônimo"),
                    municipio_ocorrido=form["municipio"],
                    tipo_denuncia=form["tipo_denuncia"],
                    tipo_crime_ambiental=form["tipo_crime_ambiental"],
                    data_ocorrido=datetime.strptime(
                        form["data_ocorrido"],
                        "%d/%m/%Y",
                    ).astimezone(tz=tz),
                    hora_ocorrido=datetime.strptime(
                        form["hora_ocorrido"],
                        "%H:%M",
                    ).astimezone(tz=tz),
                    descricao=form["descricao_ocorrido"],
                    localizacao_ocorrido=form["local_ocorrido"],
                    numero_denunciante=sender,
                )
                next_menu = "main"

        cache.set(cache_key, state, timeout=3600)
        logger.info("state end of %s: %s", menu_id, state)
        send_whatsapp_message(sender, response_text)
        return HttpResponse(status=200)

    except Exception as e:
        logger.exception("Erro no webhook")
        return HttpResponse(
            json.dumps({"error": str(e)}),
            content_type="application/json",
            status=500,
        )
