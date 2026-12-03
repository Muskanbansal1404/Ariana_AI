import eel
import os
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted

API_KEY = os.getenv("Google_Gemini_API_Key")

chatstr = ""


@eel.expose
def handleUserQuery(user_query):
    global chatstr

    genai.configure(api_key=API_KEY)

    chatstr += f"{user_query}\n"

    generation_config = {
        "temperature": 0.7,
        "top_p": 0.9,
        "top_k": 50,
        "max_output_tokens": 500,
        "response_mime_type": "text/plain",
    }

    model = genai.GenerativeModel(
        model_name="gemini-3.8-flash",
        generation_config=generation_config,
    )

    try:
        chat_session = model.start_chat(history=[])

        response = chat_session.send_message(chatstr)

        eel.handleAIResponse(response.text)

        chatstr += f"{response.text}\n"

        return response.text

    except ResourceExhausted:
        error_message = (
            "Sorry, Gemini API daily request limit has been reached. "
            "Please try again later."
        )
        print(error_message)
        eel.handleAIResponse(error_message)
        return error_message

    except Exception as e:
        print(f"Error generating response: {e}")

        error_message = "Sorry, something went wrong. Please try again."
        eel.handleAIResponse(error_message)
        return error_message