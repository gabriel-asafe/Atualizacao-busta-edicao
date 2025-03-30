# Define the menu structure
MENU_STRUCTURE = {
    "main": {
        "title": "Welcome! Please choose an option:",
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

@csrf_exempt
@require_http_methods(["POST"])
def whatsapp_webhook(request):
    """Handle incoming WhatsApp service messages and respond with a menu."""
    try:
        # Parse the incoming JSON data
        data = json.loads(request.body)

        # Extract the sender's phone number and message from the webhook payload
        sender_number = data.get("from", "")  # The sender's phone number
        message = data.get("message", {}).get("text", "").strip()

        # Get the current conversation state for this user
        # Cache key format: whatsapp_state_{phone_number}
        cache_key = f"whatsapp_state_{sender_number}"
        conversation_state = cache.get(cache_key, {"menu": "main", "last_message": None})

        current_menu = conversation_state["menu"]
        menu = MENU_STRUCTURE.get(current_menu, MENU_STRUCTURE["main"])

        # Handle the conversation based on state
        if message.isdigit():
            # User selected a menu option
            selected_option = menu["options"].get(message)

            if selected_option:
                # Valid menu selection
                if selected_option["response"]:
                    # This is a final response
                    response_text = selected_option["response"]
                    # Reset to main menu after response
                    conversation_state["menu"] = "main"
                elif selected_option["next_menu"]:
                    # This leads to another menu
                    response_text = get_menu_text(selected_option["next_menu"])
                    conversation_state["menu"] = selected_option["next_menu"]
                else:
                    # Invalid option configuration
                    response_text = "Invalid option. Please try again."
            else:
                # Invalid number selection
                response_text = f"Please select a valid option:\n\n{get_menu_text(current_menu)}"
        else:
            # Non-numeric input, show current menu
            response_text = f"Please select a valid option:\n\n{get_menu_text(current_menu)}"

        # Update the conversation state
        conversation_state["last_message"] = message
        cache.set(cache_key, conversation_state, timeout=3600)  # 1 hour timeout

        # Log the conversation state and message
        print(f"User {sender_number} in menu {current_menu} sent: {message}")

        # Prepare the response payload
        response_data = {
            "to": sender_number,
            "message": response_text,
        }

        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json",
            status=200,
        )

    except json.JSONDecodeError:
        return HttpResponse(
            json.dumps({"error": "Invalid JSON"}),
            content_type="application/json",
            status=400,
        )
    except Exception as e:
        return HttpResponse(
            json.dumps({"error": str(e)}),
            content_type="application/json",
            status=500,
        )
