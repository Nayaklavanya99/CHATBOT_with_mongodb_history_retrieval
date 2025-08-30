# Structured Chatbot

This project is a Gradio-based chatbot using OpenRouter's API and MongoDB for chat history.

## Features

- Clean Gradio interface
- Session management (multiple users)
- Stores chat history in MongoDB
- Uses OpenRouter API (GPT-4o-mini) for responses
- Structured, factual answers in bullet points or numbered lists

## How to Run Locally

1. **Install dependencies**
   ```sh
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   - Create a `.env` file with:
     - `OPENROUTER_API_KEY`
     - `MONGO_URI`
     - `DB_NAME`
   - Example:
     ```
     OPENROUTER_API_KEY="your-api-key"
     MONGO_URI="your-mongo-uri"
     DB_NAME="your-db-name"
     ```

3. **Start the app**
   ```sh
   python app.py
   ```

4. **Usage**
   - Enter your session ID
   - Type your question and press Enter
   - The bot will reply with structured, factual answers
   - Chat history is stored per session in MongoDB

## Troubleshooting

- **MongoDB SSL Error:**  
  Ensure your system date/time is correct.  
  Certificates must be valid for SSL connections.

- **API Errors:**  
  Check your API key and network connection.

##