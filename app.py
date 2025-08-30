import os
import requests
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import datetime
import certifi
import gradio as gr

# 🔹 Load variables from .env file
load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")

# 🔹 Setup MongoDB client with SSL cert fix
try:
    mongo_client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
    mongo_client.admin.command('ping')
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    exit(1)

db = mongo_client[DB_NAME]
history_collection = db["history"]

# 🔹 OpenRouter endpoint
url = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

def ask_bot(question: str, session_id: str = "user1"):
    try:
        past_messages = list(history_collection.find({"session_id": session_id}))
    except Exception as e:
        return f"MongoDB Error: {e}"

    messages = [
        {
            "role": "system",
            "content": (
                "You are an assistant that provides clear, structured answers. "
                "Always respond with facts only, in bullet points or numbered lists. "
                "No decoration, no unnecessary text."
            ),
        }
    ]

    for msg in past_messages:
        try:
            messages.append({"role": "user", "content": msg["user"]})
            messages.append({"role": "assistant", "content": msg["bot"]})
        except KeyError:
            continue

    messages.append({"role": "user", "content": question})

    data = {"model": "openai/gpt-4o-mini", "messages": messages}

    try:
        response = requests.post(url, headers=headers, json=data)
    except Exception as e:
        return f"Request Error: {e}"

    if response.status_code == 200:
        try:
            result = response.json()
            bot_reply = result["choices"][0]["message"]["content"]
        except Exception as e:
            return f"API Response Error: {e}"

        try:
            history_collection.insert_one({
                "session_id": session_id,
                "user": question,
                "bot": bot_reply,
                "timestamp": datetime.utcnow()
            })
        except Exception as e:
            return f"MongoDB Insert Error: {e}"

        return bot_reply
    else:
        return f"Error {response.status_code}: {response.text}"

def chat_interface(user_input, session_id, history):
    bot_reply = ask_bot(user_input, session_id=session_id)
    history = history or []
    history.append((user_input, bot_reply))
    return history, history

with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🤖 Structured Chatbot")
    gr.Markdown("Type your question below. The bot will reply with clear, structured answers.")
    session_id = gr.Textbox(label="Session ID", value="user1")
    chatbot = gr.Chatbot(label="Chat History", bubble_full_width=False)
    user_input = gr.Textbox(label="You:", placeholder="Type your question and press Enter")
    state = gr.State([])

    def submit(user_input, session_id, history):
        return chat_interface(user_input, session_id, history)

    user_input.submit(
        submit,
        inputs=[user_input, session_id, state],
        outputs=[chatbot, state]
    )
