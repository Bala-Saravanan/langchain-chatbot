# AI Chatbot

A web-based AI chatbot built using **FastAPI, LangChain, Groq, and SQLite**. It provides conversational AI responses, Markdown rendering, syntax highlighting, and persistent chat history.

## Features

- **AI-powered conversations** using Groq's LLM API.
- **FastAPI backend** for handling chat requests and responses.
- **LangChain integration** for prompt management and LLM interaction.
- **Persistent chat history** using SQLite and SQLAlchemy ORM.
- **Session-based conversations** to maintain separate chat histories.
- **Markdown rendering** for formatted AI responses.
- **Code syntax highlighting** using Highlight.js.
- **HTML sanitization** using DOMPurify.

## Tech Stack

| Technology            | Purpose                               |
| --------------------- | ------------------------------------- |
| Python                | Backend programming language          |
| FastAPI               | REST API development                  |
| LangChain             | LLM integration and prompt management |
| Groq                  | AI inference provider                 |
| SQLite                | Persistent data storage               |
| SQLAlchemy            | Database ORM                          |
| Pydantic              | Request and response validation       |
| HTML, CSS, JavaScript | Frontend                              |
| Marked.js             | Markdown rendering                    |
| Highlight.js          | Code syntax highlighting              |
| DOMPurify             | HTML sanitization                     |

## Project Structure

```text
chatbot-with-langchain/
│
├── main.py              # FastAPI application and frontend
├── chat_history.db      # SQLite database (created automatically)
├── .env                 # Environment variables
├── .gitignore           # Files excluded from Git
└── README.md            # Project documentation
```

## Getting Started

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd chatbot-with-langchain
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```powershell
.\venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install fastapi uvicorn python-dotenv langchain-core langchain-groq sqlalchemy
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/).

**Important:** Never commit your `.env` file or expose your API key publicly.

### 5. Run the Application

```bash
uvicorn main:app --reload
```

Open the application in your browser:

```text
http://127.0.0.1:8000
```

## API Endpoints

| Method | Endpoint        | Description                                  |
| ------ | --------------- | -------------------------------------------- |
| GET    | `/`             | Serves the chatbot frontend                  |
| GET    | `/health-check` | Checks application availability              |
| POST   | `/chat`         | Sends a message and generates an AI response |
| GET    | `/history`      | Retrieves chat history for a session         |

### POST `/chat`

**Request Body:**

```json
{
  "message": "Explain what FastAPI is",
  "session_id": "your-session-id"
}
```

**Response:**

```json
{
  "response": "FastAPI is a modern Python web framework..."
}
```

### GET `/history`

**Query Parameter:**

```text
/history?session_id=your-session-id
```

Returns the conversation history associated with the given session.

## How It Works

1. The user enters a message through the web interface.
2. JavaScript sends the message and session ID to the FastAPI backend.
3. FastAPI retrieves previous conversation messages from SQLite using SQLAlchemy.
4. LangChain constructs the conversation prompt.
5. Groq generates an AI response.
6. The response is parsed and returned to the frontend.
7. Both the user message and AI response are stored in SQLite.
8. The frontend renders the response using Markdown and syntax highlighting.

## Database

The application uses SQLite for persistent conversation storage.

SQLAlchemy ORM manages database operations through a `Message` model containing:

| Column       | Description                            |
| ------------ | -------------------------------------- |
| `id`         | Unique message identifier              |
| `session_id` | Identifies the conversation            |
| `role`       | Message sender (`user` or `assistant`) |
| `content`    | Message content                        |
| `timestamp`  | Message creation time                  |

The database and required table are created automatically when the application starts.

## Future Improvements

- Implement user authentication.
- Add support for multiple conversations.
- Add conversation deletion and management.
- Implement token-aware conversation history management.
- Improve API error handling and rate-limit handling.
- Deploy the application to a cloud platform.

## License

This project is open-source and available under the [MIT License](LICENSE).
