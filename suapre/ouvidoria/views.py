import json
import logging

import httpx
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

logger = logging.getLogger(__name__)


# Define the menu structure
MENU_STRUCTURE = {
    "main": {
        "title": "Please choose an option:",
        "options": {
            "1": {
                "text": "tell me who you are",
                "response": "I am a bot",
                "next_menu": None,
            },
            "2": {
                "text": "more options",
                "response": None,
                "next_menu": "more_options",
            },
        },
    },
    "more_options": {
        "title": "More options available:",
        "options": {
            "1": {
                "text": "what do you do?",
                "response": "Right now, nothing",
                "next_menu": None,
            },
            "2": {
                "text": "back to main menu",
                "response": None,
                "next_menu": "main",
            },
        },
    },
}


def get_menu_text(menu_id):
    """Generate the text for a specific menu."""
    menu = MENU_STRUCTURE.get(menu_id, MENU_STRUCTURE["main"])
    text = f"{menu['title']}\n\n"
    for key, option in menu["options"].items():
        text += f"{key}. {option['text']}\n"
    return text


def send_whatsapp_message(to_number, text):
    url = (
        "https://graph.facebook.com/"
        f"{settings.WHATSAPP_API_VERSION}/{settings.WHATSAPP_PHONE_NUMBER_ID}/"
        "messages"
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
        "WhatsApp response status: %s, body: %s",
        response.status_code,
        response.text,
    )


@csrf_exempt
@require_http_methods(["GET", "POST"])
def webhook_view(request):  # noqa: PLR0912, C901
    """Handle incoming WhatsApp messages and respond with a menu."""
    if request.method == "GET":
        # Verificação do token
        verify_token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")

        if verify_token == settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN:
            return HttpResponse(challenge, status=200)
        return HttpResponse("Erro: token de verificação inválido", status=403)

    try:
        # Parse incoming JSON data
        data = json.loads(request.body)

        # Extração segura dos dados
        changes = data.get("entry", [])[0].get("changes", [])[0]
        value = changes.get("value", {})

        messages = value.get("messages", [])
        contacts = value.get("contacts", [])

        if not messages or not contacts:
            return HttpResponse(
                json.dumps({"status": "no message to process"}),
                content_type="application/json",
                status=200,
            )

        message_data = messages[0]
        contact_data = contacts[0]

        # Dados principais
        sender_number = contact_data.get("wa_id", "")
        message_type = message_data.get("type", "")
        message = ""

        if message_type == "text":
            message = message_data.get("text", {}).get("body", "").strip()

        # Estado da conversa no cache
        cache_key = f"whatsapp_state_{sender_number}"
        conversation_state = cache.get(
            cache_key,
            {"menu": "main", "last_message": None},
        )
        current_menu = conversation_state["menu"]
        menu = MENU_STRUCTURE.get(current_menu, MENU_STRUCTURE["main"])

        # Lógica de navegação no menu
        if message.isdigit():
            selected_option = menu["options"].get(message)
            if selected_option:
                if selected_option["response"]:
                    response_text = selected_option["response"]
                    conversation_state["menu"] = "main"
                elif selected_option["next_menu"]:
                    response_text = get_menu_text(selected_option["next_menu"])
                    conversation_state["menu"] = selected_option["next_menu"]
                else:
                    response_text = "Invalid option. Please try again."
            else:
                response_text = (
                    "Please select a valid "
                    f"option:\n\n{get_menu_text(current_menu)}"
                )
        else:
            response_text = (
                "Please select a valid "
                f"option:\n\n{get_menu_text(current_menu)}"
            )

        # Atualiza estado no cache
        conversation_state["last_message"] = message
        cache.set(cache_key, conversation_state, timeout=3600)

        # Log
        logger.info(
            "User %s in menu %s sent: %s",
            sender_number,
            current_menu,
            message,
        )

        # Resposta
        send_whatsapp_message(sender_number, response_text)
        return HttpResponse(status=200)
    except json.JSONDecodeError:
        logger.exception("Erro na leitura do JSON")
        return HttpResponse(
            json.dumps({"error": "Invalid JSON"}),
            content_type="application/json",
            status=400,
        )
    except Exception as e:
        logger.exception("Erro no Webhook")
        return HttpResponse(
            json.dumps({"error": str(e)}),
            content_type="application/json",
            status=500,
        )
