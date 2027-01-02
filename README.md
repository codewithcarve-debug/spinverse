
# 🚀 Spinverse

**Discover Ideas. Explore Possibilities. Build Something Amazing.**

Spinverse is an AI-powered project idea discovery platform that helps developers find inspiration and turn ideas into real-world projects.

### ✨ Features

- 🎡 **Spin Wheel:** Discover random project ideas with an interactive wheel.
- 🤖 **AI Idea Generation:** Generate creative project ideas using AI.
- 🌍 **Community Ideas:** Explore projects shared by other developers.
- ❤️ **Idea Management:** Save, explore, and track your favourite ideas.
- 💬 **AI Project Assistant:** Get project requirements, guidance, and development support.
- 🌐 **Multi-language Support:** Translate AI conversations into multiple languages.

---

### 🛠️ AI Setup Requirements

Spinverse uses **Ollama** to run a locally hosted Qwen language model. The deployed backend connects to the local AI service through **Cloudflare Tunnel** for AI features that require remote access.

To use these AI-powered features:

1. Install [Ollama](https://ollama.com/) on your computer.
2. Download the required Qwen model:

   ```bash
   ollama pull qwen3:1.7b
   ```

3. Keep Ollama running on your computer.
4. Configure Cloudflare Tunnel to securely connect your local AI service with the deployed backend.

**Important Notes:**
- Your computer must remain powered on and connected to the internet while using AI features that depend on your local Ollama service.
- Those AI features will be unavailable when your local Ollama service is offline.
- The Spinverse website remains accessible independently of your local AI service.
- Do not expose your Ollama API publicly without authentication or access controls.

---

### 🤖 AI Idea Generation (Local Execution)

The AI Idea Generation Agent runs locally on your laptop using **Ollama and ChromaDB**.

Idea generation is disabled on the deployed API and can only be executed through your local backend.

#### 1. Clone the Repository

Clone the Spinverse repository and set up the backend locally.

#### 2. Create Environment Configuration

Create a `.env` file inside the backend directory.

#### 3. Generate a Secret Key

Generate a secure secret key for local authentication by running this command in your terminal:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the generated value and use it as your local `SECRET_KEY`.

#### 4. Configure Local Environment Variables

Add the following configuration to your local `.env` file:

```env
# Application need
APP_NAME="Spinverse API"
DATABASE_URL=postgresql+psycopg2://<username>:<password>@localhost:5432/<db_name>
SECRET_KEY=paste_your_generated_local_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
IDEA_SIMILARITY_THRESHOLD=40

# Chroma Db
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Ollama Configuration
OLLAMA_HOST=http://127.0.0.1:11434
MODEL=qwen3:1.7b

# Cors Originins
CORS_ORIGINS=http://localhost:5173,http://localhost:5174,http://localhost:5175,http://127.0.0.1:5173,http://127.0.0.1:5174

# Use to distinguish belongs to live or local
ALLOW_OLLAMA_USE_PROXY=False
ALLOW_IDEA_GENERATION=True
ALLOW_CONVERSATION=True
```

**Database Configuration:**

Choose the database connection according to where you want generated ideas to be stored:

- **Local PostgreSQL:** Use your local PostgreSQL connection string to store ideas in your local database.
- **Production PostgreSQL:** Use your production PostgreSQL connection string if you want locally generated ideas to appear on the deployed Spinverse website.

#### 5. Install and Start Ollama

Install [Ollama](https://ollama.com/) and download the required model:

```bash
ollama pull qwen3:1.7b
```

Make sure Ollama is running on your laptop.

#### 6. Set Up Python Environment

Activate your Python virtual environment and install the backend dependencies.

#### 7. Run the Backend

Start your local FastAPI backend and execute the AI Idea Generation Agent.

**Local Environment Notes:**
- Only the AI Idea Generation Agent needs to run locally.
- `OLLAMA_HOST` points directly to your locally running Ollama service.
- `ALLOW_OLLAMA_USE_PROXY=False` ensures the local backend connects directly to Ollama without using the authenticated proxy.
- `OLLAMA_PROXY_TOKEN` is not required for direct local Ollama connections.
- `ALLOW_IDEA_GENERATION=True` enables local idea generation.
- Cloudflare Tunnel is not required for local idea generation.
- ChromaDB uses local persistent storage for storing and retrieving idea embeddings.
- Your laptop must remain powered on while the local agent is running.
- Accepted ideas are saved to whichever PostgreSQL database is configured in `DATABASE_URL`.

---

### ☁️ Configure Cloudflare Tunnel for Live AI Features

The deployed Spinverse backend uses **Cloudflare Tunnel** to communicate with the Ollama service running on your local laptop.

This setup uses an authenticated Ollama proxy to protect your local Ollama API.

#### Prerequisite: Deploy Spinverse First

Before testing the Cloudflare Tunnel integration with Spinverse, you must deploy your application to a live hosting platform.

If you want a free deployment option, you can use:

- **Backend:** [Render](https://render.com/)
- **Frontend:** [Vercel](https://vercel.com/)

Deploy your FastAPI backend on Render and your React frontend on Vercel.

Once both are deployed and connected, you can configure Cloudflare Tunnel to connect your live backend with your locally running Ollama proxy.

You can complete the local Ollama and proxy setup beforehand, but end-to-end testing of the live integration requires a deployed backend.

**Note:** Free hosting plans have usage limits and availability restrictions. Check the providers' current plans before deployment.

#### 1. Install Cloudflared

Download and install Cloudflared for your operating system:

[Cloudflare Tunnel Installation Guide](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)

Verify the installation:

```bash
cloudflared --version
```

#### 2. Start Ollama

Make sure Ollama is running on your laptop.

Your local Ollama service should be available at:

```text
http://127.0.0.1:11434
```

Download the required model if you have not already:

```bash
ollama pull qwen3:1.7b
```

#### 3. Start the Authenticated Ollama Proxy

Start your authenticated Ollama proxy service.

In this setup, the proxy runs on:

```text
http://127.0.0.1:11435
```

The proxy authenticates incoming requests using `OLLAMA_PROXY_TOKEN` before forwarding them to Ollama.

#### 4. Start Cloudflare Quick Tunnel

Open another terminal and execute:

```bash
cloudflared tunnel --url http://localhost:11435
```

Cloudflared will generate a public HTTPS URL similar to:

```text
https://your-random-name.trycloudflare.com
```

Copy the generated URL.

**Important:** Keep the Cloudflared terminal running. The Quick Tunnel URL may change whenever you restart the tunnel.

#### 5. Configure Render Environment Variables

Open your Spinverse backend service in the Render Dashboard.

Navigate to **Environment** and configure:

```env
OLLAMA_HOST=https://your-random-name.trycloudflare.com
OLLAMA_PROXY_TOKEN=your_proxy_authentication_token
ALLOW_OLLAMA_USE_PROXY=True
```

Use the actual URL generated by Cloudflare and the same authentication token configured in your local proxy.

Save the environment variables and allow Render to redeploy if required.

#### 6. Verify the Connection

Make sure all three services are running:

- Ollama on port `11434`.
- Authenticated Ollama proxy on port `11435`.
- Cloudflare Tunnel forwarding traffic to port `11435`.

Test the AI Project Assistant from the deployed Spinverse website.

**Cloudflare Tunnel Notes:**
- Your laptop must remain powered on and connected to the internet.
- Ollama, the proxy and Cloudflare Tunnel must remain running for remote AI features to work.
- Do not expose the raw Ollama API publicly. Use the authenticated proxy.
- Never commit your proxy token or other credentials to GitHub.
- For a permanent URL, configure a named Cloudflare Tunnel with your own domain instead of using a Quick Tunnel.
- Cloudflare Tunnel is required for remote AI features such as Chat, but not for local Idea Generation.

---

### ☁️ Live Environment Configuration (Render)

The deployed Spinverse backend runs on Render and connects to the production PostgreSQL database.

Idea generation is intentionally disabled on the live API. Other application features, including Chat, can continue using the configured AI proxy and Cloudflare Tunnel.

Configure the following environment variables in your Render dashboard:

```env
APP_NAME="Spinverse API"

DATABASE_URL=your_production_postgresql_database_url

SECRET_KEY=your_production_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

MODEL=qwen3:1.7b
IDEA_SIMILARITY_THRESHOLD=40
EMBEDDING_MODEL=all-MiniLM-L6-v2

OLLAMA_HOST=your_cloudflare_tunnel_url
OLLAMA_PROXY_TOKEN=your_proxy_authentication_token
ALLOW_OLLAMA_USE_PROXY=True

ALLOW_IDEA_GENERATION=False
```

**Live Environment Notes:**
- `ALLOW_IDEA_GENERATION=False` prevents idea generation through the deployed API.
- `OLLAMA_HOST` points to the Cloudflare Tunnel endpoint used by the live backend.
- `ALLOW_OLLAMA_USE_PROXY=True` enables authenticated proxy communication for live AI features.
- `OLLAMA_PROXY_TOKEN` is required when the backend uses the authenticated Ollama proxy.
- The production database stores application data.
- Chat and other AI features can continue using the existing Cloudflare Tunnel setup.
- Keep your Cloudflare Tunnel and Ollama service running while remote AI features depend on them.

---

### 🔐 Environment Configuration Summary

| Configuration | Live (Render) | Local (Laptop) |
|---|---|---|
| Backend | Render | Local FastAPI |
| Frontend | Vercel | Local React |
| Database | Production PostgreSQL | Local or Production PostgreSQL |
| Ollama | Cloudflare Tunnel | Local Ollama |
| ChromaDB | Not used for local agent execution | Local persistent storage |
| `OLLAMA_HOST` | Cloudflare Tunnel URL | `http://127.0.0.1:11434` |
| `OLLAMA_PROXY_TOKEN` | Required | Not required for direct connection |
| `ALLOW_OLLAMA_USE_PROXY` | `True` | `False` |
| `ALLOW_IDEA_GENERATION` | `False` | `True` |
| Idea Generation Agent | Disabled | Enabled |

**Security Notes:**
- Never commit your `.env` file, database credentials, secret keys, or tokens to GitHub.
- Use separate secret keys for local and production environments.
- Rotate any credentials that have been exposed.
- Do not expose your Ollama API publicly without authentication or access controls.

---

### 🎯 Goal

To make project discovery easier, inspire developers, and help turn imagination into implementation.

---

**Built with passion by CodeWithNav ❤️**
