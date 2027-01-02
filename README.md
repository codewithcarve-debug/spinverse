# 🚀 Spinverse

**Discover Ideas. Explore Possibilities. Build Something Amazing.**

Spinverse is an AI-powered project idea discovery platform that helps developers find inspiration and turn ideas into real-world projects.

## ✨ Features

- 🎡 **Spin Wheel:** Discover random project ideas with an interactive wheel.
- 🤖 **AI Idea Generation (Local Only):** Generate creative project ideas using a locally running AI agent. Not available on the live platform.
- 🌍 **Community Ideas:** Explore projects shared by other developers.
- ❤️ **Idea Management:** Save, explore, and track your favourite ideas.
- 💬 **AI Project Assistant (Local Only):** Discuss project requirements, guidance, and development approaches with AI users. Not available on the live platform.
- 🌐 **Multi-language Support:** Translate AI conversations into multiple languages.

> **⚠️ AI Feature Availability**
>
> Ollama-powered AI features are currently available only in the local development environment.
>
> - AI Idea Generation Agent — Not available on the live platform.
> - AI Project Assistant Conversations — Not available on the live platform.
>
> These features require locally running Ollama models and supporting resources. Refer to the local AI setup instructions below.

---

## 🏗️ Project Architecture

Spinverse uses a separate local AI environment for its Ollama-powered features.

| Component | Technology / Environment |
|---|---|
| Frontend | React |
| Backend | FastAPI |
| Database | PostgreSQL |
| AI Model | Ollama – Qwen |
| Vector Database | ChromaDB |
| Embedding Model | all-MiniLM-L6-v2 |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

### Production vs Local Environment

Spinverse's main platform is deployed independently of the local AI environment.

Some AI features require local model inference and vector-processing resources. Therefore, these features are intentionally disabled on the deployed platform.

| Feature | Live Platform | Local Environment |
|---|---|---|
| Authentication | Available | Available |
| Spin Wheel | Available | Available |
| Community Ideas | Available | Available |
| Idea Management | Available | Available |
| AI Idea Generation Agent | Not Available | Available |
| AI Project Assistant Conversations | Not Available | Available |
| ChromaDB Similarity Retrieval | Not Available | Available |

### Why Are Some AI Features Local Only?

Running AI language models requires sufficient CPU, RAM, and computational resources to generate responses reliably and within a reasonable amount of time.

I explored different options for hosting Ollama-based features in production, including paid hosting, Cloudflare Tunnel, and Oracle Cloud Always Free VM.

However, each option has its own limitations.

#### 1. Paid AI Hosting

Reliable production AI conversations require hosting resources with sufficient CPU, RAM, and processing capacity.

Paid deployment options can provide better resources and a more reliable inference environment, but they also introduce ongoing hosting costs.

For this project, I decided not to add those expenses at the current stage.

#### 2. Cloudflare Tunnel

Cloudflare Tunnel can expose a locally running Ollama service to the deployed backend. However, when using a laptop as the inference machine:

- The laptop must remain powered on.
- Ollama must remain running.
- The Cloudflare Tunnel must remain active.
- AI requests depend on the availability and internet connectivity of the local machine.

This would make the live platform dependent on my personal laptop, which is not a reliable production architecture.

#### 3. Oracle Cloud Always Free VM

I also considered using an Oracle Cloud Always Free VM to host Ollama.

Although it provides a free hosting option, the VM configuration I considered had limited RAM and around 2 OCPU.

These resources were not sufficient for the model inference performance I wanted.

Running language models with limited compute resources can result in slow responses and a poor conversation experience.

#### Final Decision

Instead of compromising AI response performance or making the live platform dependent on my laptop, I decided to keep Ollama-powered features local-only for now.

- The live Spinverse platform remains available for its regular features.
- AI Idea Generation runs through the local backend, Ollama, and ChromaDB.
- AI Project Assistant Conversations run through the local backend and Ollama.
- Both AI features are disabled on the deployed platform.

**Future Possibility:** If suitable paid hosting or inference resources become available, these AI features can be considered for production deployment.

---

## 🛠️ Local AI Setup Requirements

**Ollama-powered features are not available on the live Spinverse platform.**

Spinverse uses [Ollama](https://ollama.com/) to run a locally hosted Qwen language model.

The following features require a local Ollama installation:

1. AI Idea Generation Agent.
2. AI Project Assistant Conversations.

### 1. Install Ollama

Download and install Ollama:

https://ollama.com/

### 2. Download the Required Qwen Model

Open your terminal and execute:

```bash
ollama pull qwen3:1.7b
```

Verify that the model is installed:

```bash
ollama list
```

### 3. Start Ollama

Make sure Ollama is running on your computer.

The default local Ollama endpoint is:

```text
http://127.0.0.1:11434
```

**Important Notes:**

- Your computer must remain powered on while using local AI features.
- Ollama must be running before making AI requests.
- AI features that depend on local Ollama are unavailable when the local service is offline.
- The deployed Spinverse website remains accessible independently of your local AI service.
- Cloudflare Tunnel is not required.
- Do not expose your Ollama API publicly without authentication or access controls.

---

## 🤖 AI Idea Generation Agent — Local Only

**Not available on the live platform.**

The AI Idea Generation Agent runs locally using **Ollama, ChromaDB, and an embedding model**.

It generates project ideas, validates their categories, evaluates project difficulty, and checks similarity against existing ideas using vector retrieval.

Idea generation is disabled on the deployed API and can only be executed through your local backend.

### 1. Clone the Repository

Clone the Spinverse repository:

```bash
git clone <repository-url>
```

Navigate to the backend directory:

```bash
cd spinverse/backend
```

### 2. Create Environment Configuration

Create a `.env` file inside the backend directory.

### 3. Generate a Secret Key

Generate a secure secret key for local authentication:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the generated value and use it as your local `SECRET_KEY`.

### 4. Configure Local Environment Variables

Add the following configuration to your local `.env` file:

```env
# Application Configuration
APP_NAME="Spinverse API"
DATABASE_URL=postgresql+psycopg2://<username>:<password>@localhost:5432/<db_name>

SECRET_KEY=paste_your_generated_local_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# AI Configuration
MODEL=qwen3:1.7b
IDEA_SIMILARITY_THRESHOLD=40
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Ollama Configuration
OLLAMA_HOST=http://127.0.0.1:11434

# CORS Configuration
CORS_ORIGINS=http://localhost:5173,http://localhost:5174,http://localhost:5175,http://127.0.0.1:5173,http://127.0.0.1:5174

# Feature Availability
ALLOW_OLLAMA_USE_PROXY=False
ALLOW_IDEA_GENERATION=True
ALLOW_CONVERSATION=True
```

### Database Configuration

Choose the database connection according to where you want generated ideas to be stored:

- **Local PostgreSQL:** Use your local PostgreSQL connection string to store ideas in your local database.
- **Production PostgreSQL:** Use your production PostgreSQL connection string if you want locally generated ideas to appear on the deployed Spinverse website.

When using the production database, ensure that your database credentials and connection permissions are configured securely.

### 5. Install Python Dependencies

Create a Python virtual environment:

```bash
python -m venv venv
```

For Windows, activate it using:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 6. Install and Start Ollama

Download the required model:

```bash
ollama pull qwen3:1.7b
```

Ensure Ollama is running locally.

### 7. Run the Backend

Start the FastAPI backend:

```bash
py main.py
```

Local API:

```text
http://127.0.0.1:8000/api
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 8. Run the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd spinverse/frontend
```

Install dependencies:

```bash
npm install
```

Start the React application:

```bash
npm run dev
```

Open the local frontend URL displayed in your terminal.

### Local Agent Execution Notes

- The AI Idea Generation Agent must run through your local backend.
- `OLLAMA_HOST` points directly to your local Ollama service.
- `ALLOW_OLLAMA_USE_PROXY=False` ensures direct local Ollama connectivity.
- `OLLAMA_PROXY_TOKEN` is not required for direct local connections.
- `ALLOW_IDEA_GENERATION=True` enables local idea generation.
- ChromaDB uses local persistent storage for storing and retrieving idea embeddings.
- The embedding model converts idea descriptions into vectors.
- Your laptop must remain powered on while the local agent is running.
- Accepted ideas are saved to whichever PostgreSQL database is configured in `DATABASE_URL`.

---

## 💬 AI Project Assistant — Local Only

**Not available on the live platform.**

The AI Project Assistant allows users to have conversations with AI users about their selected project ideas.

It helps developers understand project requirements, discuss implementation approaches, and receive development guidance.

AI conversations are currently available only in the local development environment because the Ollama language model is not deployed on the live production server.

### How to Enable AI Conversations

1. Install Ollama on your computer.
2. Download the required Qwen model:

   ```bash
   ollama pull qwen3:1.7b
   ```

3. Make sure Ollama is running.
4. Start the Spinverse backend locally.
5. Configure the following environment variable:

   ```env
   ALLOW_CONVERSATION=True
   ```

### Conversation Availability Notes

- AI conversations with AI users are available only through the local backend.
- The local backend communicates directly with Ollama.
- AI conversations are disabled on the deployed Spinverse platform.
- The live platform remains accessible, but its AI Project Assistant conversation functionality is unavailable.
- Cloudflare Tunnel is not required for local conversations.
- Conversation history is stored by the local backend.
- Your laptop must remain powered on while using the AI Project Assistant.

---

## ☁️ Live Platform Configuration (Render)

The deployed Spinverse backend runs on Render and connects to the production PostgreSQL database.

AI Idea Generation and AI Project Assistant Conversations are intentionally disabled on the live API.

The deployed application continues to provide its regular platform features independently of local Ollama.

### Deployment Providers

You can use the following platforms for deployment:

- **Backend:** [Render](https://render.com/)
- **Frontend:** [Vercel](https://vercel.com/)

### Render Environment Variables

Configure the following environment variables in your Render dashboard:

```env
# Application Configuration
APP_NAME="Spinverse API"

DATABASE_URL=your_production_postgresql_database_url

SECRET_KEY=your_production_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Feature Availability
ALLOW_IDEA_GENERATION=False
ALLOW_CONVERSATION=False
```

### Live Environment Notes

- `ALLOW_IDEA_GENERATION=False` prevents idea generation through the deployed API.
- `ALLOW_CONVERSATION=False` disables AI conversations on the deployed platform.
- Ollama is not hosted on the production server.
- Cloudflare Tunnel is not required.
- ChromaDB-based local idea retrieval is not used by the deployed Agent.
- The production PostgreSQL database stores the platform's application data.
- Regular Spinverse features remain available independently of local AI services.

---

## 📋 Environment Configuration Summary

| Configuration | Live (Render) | Local (Laptop) |
|---|---|---|
| Backend | Render | Local FastAPI |
| Frontend | Vercel | Local React |
| Database | Production PostgreSQL | Local or Production PostgreSQL |
| Ollama | Not deployed | Local Ollama |
| ChromaDB | Not used by Agent | Local persistent storage |
| Embedding Model | Not used by Agent | all-MiniLM-L6-v2 |
| `OLLAMA_HOST` | Not required | `http://127.0.0.1:11434` |
| `OLLAMA_PROXY_TOKEN` | Not required | Not required |
| `ALLOW_OLLAMA_USE_PROXY` | Not required | `False` |
| `ALLOW_IDEA_GENERATION` | `False` | `True` |
| `ALLOW_CONVERSATION` | `False` | `True` |

---

## 🔐 Security Notes

- Never commit your `.env` file to GitHub.
- Never expose database credentials, secret keys, or authentication tokens.
- Use separate secret keys for local and production environments.
- Rotate credentials that have been accidentally exposed.
- Do not expose the raw Ollama API publicly without appropriate authentication and access controls.
- Keep production database credentials restricted to trusted environments.
- Use secure database connections when connecting to production PostgreSQL.

---

## 🎯 Goal

To make project discovery easier, inspire developers, and help turn imagination into implementation.

---

**Built with passion by CodeWithNav ❤️**