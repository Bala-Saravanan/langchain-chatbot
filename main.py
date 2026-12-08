import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel
from sqlalchemy import create_engine, String, Text, Integer, DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session
from datetime import datetime


class Request(BaseModel):
    message: str
    session_id: str


class ChatResponse(BaseModel):
    response: str


DATABASE_URL = "sqlite:///./chat_history.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in .env")

app = FastAPI()

# LLM configuration
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7,
)

parser = StrOutputParser()


# Health check endpoint
@app.get("/health-check")
async def root():
    return {"message": "Hello, World!"}


# Frontend endpoint
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Chatbot</title>

        <!-- Markdown Parser -->
        <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>

        <!-- Syntax Highlighting -->
        <link rel="stylesheet"
        href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/styles/github.min.css">

        <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/highlight.min.js"></script>

        <!-- HTML Sanitizer -->
        <script src="https://cdn.jsdelivr.net/npm/dompurify@3.2.6/dist/purify.min.js"></script>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background-color: #f4f4f9;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }

            .chat-container {
                width: 1400px;
                height: 650px;
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                display: flex;
                flex-direction: column;
                overflow: hidden;
            }

            .chat-box {
                flex: 1;
                padding: 20px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 15px;
            }

            .message {
                padding: 12px 15px;
                border-radius: 8px;
                max-width: 85%;
                overflow-wrap: anywhere;
            }

            .user {
                background: #007bff;
                color: white;
                align-self: flex-end;
                white-space: pre-wrap;
            }

            .assistant {
                background: #e9ecef;
                color: #222;
                align-self: flex-start;
                line-height: 1.6;
            }

            /* Markdown Styling */

            .assistant h1,
            .assistant h2,
            .assistant h3 {
                margin: 12px 0 8px;
            }

            .assistant p {
                margin: 8px 0;
            }

            .assistant ul,
            .assistant ol {
                padding-left: 22px;
            }

            .assistant pre {
                background: #f6f8fa;
                padding: 12px;
                border-radius: 6px;
                overflow-x: auto;
            }

            .assistant code {
                font-family: Consolas, monospace;
            }

            .assistant :not(pre) > code {
                background: #ddd;
                padding: 2px 5px;
                border-radius: 4px;
            }

            .assistant table {
                border-collapse: collapse;
                display: block;
                overflow-x: auto;
                max-width: 100%;
            }

            .assistant th,
            .assistant td {
                border: 1px solid #ccc;
                padding: 8px;
            }

            .assistant blockquote {
                border-left: 3px solid #888;
                padding-left: 12px;
                color: #555;
            }

            .assistant a {
                color: #007bff;
            }

            .chat-input {
                display: flex;
                border-top: 1px solid #ddd;
                padding: 12px;
                background: white;
            }

            .chat-input input {
                flex: 1;
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 5px;
                outline: none;
            }

            .chat-input button {
                padding: 10px 20px;
                background: #007bff;
                color: white;
                border: none;
                border-radius: 5px;
                margin-left: 8px;
                cursor: pointer;
            }

            .chat-input button:hover {
                background: #0056b3;
            }

            .chat-input button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
            }
        </style>
    </head>

    <body>

        <div class="chat-container">

            <div id="chat-box" class="chat-box"></div>

            <div class="chat-input">

                <input
                    type="text"
                    id="message-input"
                    placeholder="Type a message..."
                    onkeypress="handleKeyPress(event)"
                >

                <button id="send-button" onclick="sendMessage()">
                    Send
                </button>

            </div>

        </div>

        <script>
            let sessionId = localStorage.getItem("chat_session_id");

            if (!sessionId) {
                sessionId = crypto.randomUUID();
                localStorage.setItem("chat_session_id", sessionId);
            }

            async function loadHistory() {

                try {

                    const response = await fetch(
                        `/history?session_id=${encodeURIComponent(sessionId)}`
                    );

                    if (!response.ok) {
                        throw new Error("Could not load history");
                    }

                    const data = await response.json();

                    data.history.forEach(msg => {
                        addMessage(
                            msg.content,
                            msg.role === "user" ? "user" : "assistant"
                        );
                    });

                } catch (error) {
                    console.error("History error:", error);
                }
            }

            window.addEventListener("DOMContentLoaded", loadHistory);
            
            // Configure Markdown
            marked.setOptions({
                gfm: true,
                breaks: true
            });

            // Add messages to chat
            function addMessage(message, sender) {

                const chatBox = document.getElementById("chat-box");

                const div = document.createElement("div");
                div.className = "message " + sender;

                if (sender === "assistant") {

                    // Convert Markdown into HTML
                    const html = marked.parse(message);

                    // Sanitize HTML
                    div.innerHTML = DOMPurify.sanitize(html);

                    // Apply syntax highlighting
                    div.querySelectorAll("pre code").forEach((block) => {
                        hljs.highlightElement(block);
                    });

                } else {

                    div.textContent = message;

                }

                chatBox.appendChild(div);
                chatBox.scrollTop = chatBox.scrollHeight;
            }


            // Send message to FastAPI
            async function sendMessage() {

                const inputField =
                    document.getElementById("message-input");

                const sendButton =
                    document.getElementById("send-button");

                const message = inputField.value.trim();

                if (!message || sendButton.disabled) return;

                addMessage(message, "user");

                inputField.value = "";
                sendButton.disabled = true;

                try {

                    const response = await fetch(
                        `/chat`,
                        {
                            method: "POST",
                            headers: {
                                "Content-Type": "application/json"
                            },
                            body: JSON.stringify({
                                message: message,
                                session_id: sessionId
                            })
                        }
                    );

                    if (!response.ok) {
                        throw new Error("API request failed");
                    }

                    const data = await response.json();

                    addMessage(data.response, "assistant");

                } catch (error) {

                    addMessage(
                        "Error connecting to server.",
                        "assistant"
                    );

                    console.error(error);

                } finally {

                    sendButton.disabled = false;
                    inputField.focus();

                }
            }


            // Send message on Enter
            function handleKeyPress(event) {

                if (event.key === "Enter") {
                    sendMessage();
                }

            }

        </script>

    </body>
    </html>
    """


# Chat endpoint
@app.post("/chat")
def chat(request: Request, db: Session = Depends(get_db)):

    # Store user message
    message = request.message
    session_id = request.session_id

    try:
        statement = (
            select(Message).where(Message.session_id == session_id).order_by(Message.id)
        )
        history = db.execute(statement).scalars().all()

        messages = [("system", "You are a helpful assistant.")]

        for msg in history:
            messages.append((msg.role, msg.content))

        messages.append(("user", message))

        prompt = ChatPromptTemplate.from_messages(messages)
        # Format prompt into messages
        formatted_prompt = prompt.format_messages()

        # Generate response
        response = llm.invoke(formatted_prompt)

        # Parse AI response into string
        parsed_response = parser.parse(response.content)

        # Store assistant response
        db.add_all(
            [
                Message(session_id=session_id, role="user", content=message),
                Message(
                    session_id=session_id, role="assistant", content=parsed_response
                ),
            ]
        )
        db.commit()

        return ChatResponse(response=parsed_response)
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate response")


@app.get("/history")
def history(session_id: str, db: Session = Depends(get_db)):
    statement = (
        select(Message).where(Message.session_id == session_id).order_by(Message.id)
    )

    messages = db.scalars(statement).all()

    return {"history": [{"role": msg.role, "content": msg.content} for msg in messages]}
