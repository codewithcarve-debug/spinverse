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

### 🛠️ AI Setup Requirements

Spinverse uses **Ollama** to run a locally hosted Qwen language model. The deployed backend connects to the local AI service through **Cloudflare Tunnel**.

To use AI-powered features:

1. Install [Ollama](https://ollama.com/) on your computer.
2. Download the required Qwen model:

   ```bash
   ollama pull qwen3:1.7b
   ```
3. Keep Ollama running on your computer.
4. Configure Cloudflare Tunnel to securely connect your local Ollama service with the deployed backend.

**Important Notes:**
- Your computer must remain powered on and connected to the internet while using AI features.
- AI-powered features will be unavailable when your local Ollama service is offline.
- The Spinverse website remains accessible independently of your local AI service.
- Do not expose your Ollama API publicly without authentication or access controls.

### 🎯 Goal

To make project discovery easier, inspire developers, and help turn imagination into implementation.

---

**Built with passion by CodeWithNav ❤️**
