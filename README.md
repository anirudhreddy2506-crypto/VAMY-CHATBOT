# 🍕 VAMY – Food Delivery Order Lifecycle Explainer

An AI-powered chatbot that explains the complete food delivery order lifecycle using **Retrieval-Augmented Generation (RAG)**, Google Gemini, ChromaDB, and Streamlit.

VAMY helps users understand how food delivery works, from order placement and restaurant confirmation to food preparation, pickup, and delivery.

## 🚀 Features

- **AI-powered Q&A:** Ask natural-language questions about food delivery processes.
- **RAG-based responses:** Retrieves relevant information from a custom knowledge base before generating answers.
- **Google Gemini integration:** Generates contextual and easy-to-understand explanations.
- **Semantic search:** Uses Sentence Transformers to find relevant knowledge.
- **ChromaDB vector database:** Stores and retrieves document embeddings.
- **User authentication:** Registration and login functionality.
- **Secure password storage:** Uses bcrypt password hashing.
- **Persistent chat history:** Stores conversations and messages in MySQL.
- **Conversation management:** Create new chats, reopen previous conversations, and delete conversations.
- **Multi-user support:** Keeps conversation history associated with individual user accounts.

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| AI Model | Google Gemini |
| AI SDK | Google GenAI |
| RAG Framework | LangChain |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Relational Database | MySQL |
| Authentication | bcrypt |
| Environment Management | python-dotenv |

## 🏗️ Project Architecture

```text
User
  |
  v
Streamlit Application
  |
  v
Authentication Module
  |
  v
Chat Interface
  |
  v
RAG Pipeline
  |
  +----------------------+
  |                      |
  v                      v
Sentence Transformers   User Query
  |                      |
  v                      v
ChromaDB Retrieval <-----+
  |
  v
Relevant Context
  |
  v
Google Gemini
  |
  v
Generated Answer
  |
  v
Streamlit Chat Interface
```

**MySQL** separately stores user accounts, conversations, and messages.

## 📂 Project Structure

```text
VAMY-Chatbot/
│
├── app.py
│
├── auth/
│   └── authentication.py
│
├── database/
│   ├── connection.py
│   ├── users.py
│   └── chat_history.py
│
├── rag/
│   ├── retriever.py
│   └── vector_store.py
│
├── data/
│   ├── food_delivery_kb.txt
│   └── vector_store/
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/anirudhreddy2506-crypto/VAMY-CHATBOT.git
cd VAMY-CHATBOT
```

### 2. Create a virtual environment

```bash
python3.12 -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=vamy_chatbot
```

Replace the placeholder values with your own credentials.

**Important:** Never upload your `.env` file or expose your API keys and database passwords on GitHub.

### 5. Set up the MySQL database

Create the database:

```sql
CREATE DATABASE vamy_chatbot;
USE vamy_chatbot;
```

Create the following tables:

- `users` – stores registered user information and password hashes.
- `conversations` – stores individual chat sessions.
- `messages` – stores user questions and chatbot responses.

Refer to the database setup instructions in the project source.

### 6. Prepare the vector database

Run the vector store creation script:

```bash
python rag/vector_store.py
```

This processes the food delivery knowledge base and stores embeddings in ChromaDB.

### 7. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## 🧠 How RAG Works in VAMY

1. The user enters a question.
2. Sentence Transformers converts the question into an embedding.
3. ChromaDB searches for semantically relevant knowledge chunks.
4. The retrieved context is passed to Google Gemini.
5. Gemini generates an answer grounded in the retrieved information.
6. The chatbot displays the response and saves the conversation in MySQL.

## 🗄️ Database Design

The application uses three MySQL tables:

| Table | Purpose |
|---|---|
| users | User registration and authentication |
| conversations | Individual conversation records |
| messages | Questions and generated answers |

Each conversation belongs to a user, and each message belongs to a conversation.

## 🎯 Project Scope

VAMY is an informational chatbot designed to explain the food delivery order lifecycle.

It does not currently provide:

- Actual food ordering.
- Live order tracking.
- Payment processing.
- Guaranteed delivery times.

## 🔮 Future Enhancements

- Cloud deployment and public access.
- Improved conversational memory.
- Enhanced RAG retrieval and response evaluation.
- Admin dashboard and analytics.
- More comprehensive food delivery knowledge sources.

## 👨‍💻 Author

**Anirudh Reddy Yenugula**

B.Tech – Artificial Intelligence and Data Science

GitHub: [@anirudhreddy2506-crypto](https://github.com/anirudhreddy2506-crypto)

---

⭐ If you find this project interesting, consider giving the repository a star!