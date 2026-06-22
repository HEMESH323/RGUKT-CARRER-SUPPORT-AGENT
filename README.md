# 🎙️ RGUKT Career Support Agent

A real-time, voice-enabled AI assistant specifically designed to support students at **Rajiv Gandhi University of Knowledge Technologies (RGUKT)**. This assistant helps students navigate their academic journey, explore career pathways, and build essential skills for the future.

---

## 🚀 Features

- **Real-time Voice Interaction**: Powered by **LiveKit**, providing a seamless, low-latency conversational experience.
- **Advanced Intelligence**: Driven by **Google Gemini 1.5 Flash** for high-quality, context-aware responses.
- **Specialized Knowledge**: Integrated with **Pinecone Assistant** to provide accurate information about RGUKT branches, GATE, software engineering, and more.
- **Multilingual Support**: Uses **Google STT/TTS** for robust voice processing.
- **Tool Integration**: Implements **MCP (Model Context Protocol)** to connect with external tools and workflows (e.g., n8n).

---

## 📂 Project Structure

This repository is divided into two main components:

| Component | Path | Description |
| :--- | :--- | :--- |
| **Frontend** | [`agent-starter-react`](./agent-starter-react) | A Next.js web application providing the user interface for the voice agent. |
| **Backend/Agent** | [`livekit-voice-agent`](./livekit-voice-agent) | The Python-based LiveKit agent that handles the voice logic and AI processing. |

---

## 🛠️ Getting Started

### 1. Prerequisites

- **Node.js** (v18 or later)
- **Python** (v3.10 or later)
- **LiveKit Cloud** account (or self-hosted instance)
- API Keys for:
  - LiveKit (Project API Key & Secret)
  - Google Gemini
  - Pinecone

### 2. Setting up the Voice Agent (Backend)

Navigate to the agent directory and install dependencies:

```bash
cd livekit-voice-agent
# Recommended: use uv for fast installation
uv sync
```

Create a `.env.local` file and add your credentials:

```bash
LIVEKIT_URL=your-livekit-url
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret
GOOGLE_API_KEY=your-gemini-api-key
PINECONE_API_KEY=your-pinecone-api-key
ASSISTANT_NAME=your-assistant-name
```

Run the agent:

```bash
python agent.py dev
```

### 3. Setting up the UI (Frontend)

Navigate to the react directory and install dependencies:

```bash
cd agent-starter-react
npm install
```

Create a `.env.local` file with your LiveKit credentials:

```bash
LIVEKIT_URL=your-livekit-url
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret
```

Run the development server:

```bash
npm run dev
```

---

## 🎯 Career Support Scope

The assistant is trained to help with:
- **Branch Selection**: Guidance on CSE, ECE, ME, CE, MME, and CHE.
- **Software/IT Pathways**: DSA, Web Development, and Competitive Programming.
- **Core Engineering**: GATE preparation and PSU opportunities.
- **Higher Education**: Roadmaps for CAT, GRE, and TOEFL.
- **Skill Building**: Internships, NPTEL certifications, and more.

---

## 📜 License

Created by **HEMESH323**.