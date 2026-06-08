# 🏏 AI Cricket Commentary Engine

A real-time, full-stack generative AI application that produces dynamic, context-aware cricket commentary using a fine-tuned T5 Transformer model. 

Featuring a modern React dashboard and a FastAPI backend, this engine utilizes Server-Sent Events (SSE) to simulate a live match broadcast, parsing play-by-play match data and streaming AI-generated commentary in real-time.

## ✨ Features
* **Custom AI Brain:** Powered by a fine-tuned Hugging Face T5 model specifically trained on cricket terminology and pacing.
* **Real-Time Streaming:** Utilizes Server-Sent Events (SSE) to stream commentary chunks instantly to the frontend.
* **Universal JSON Parser:** Automatically adapts to both flat-list and nested-dictionary match data formats.
* **Dynamic Dashboard:** React-built UI featuring a live ticker, over tracking, and an interactive commentary feed.

## 🛠️ Tech Stack
* **Frontend:** React, Vite, CSS (Dark Mode UI)
* **Backend:** Python, FastAPI, Uvicorn, asyncio
* **Machine Learning:** PyTorch, Hugging Face Transformers (`T5ForConditionalGeneration`)

## 🚀 Local Setup & Installation

### 1. Clone the Repository
\`\`\`bash
git clone https://github.com/yourusername/ai-cricket-commentary-engine.git
cd ai-cricket-commentary-engine
\`\`\`

### 2. Backend Setup (FastAPI & AI Model)
Navigate to the backend directory and install dependencies:
\`\`\`bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install fastapi uvicorn transformers torch pydantic python-multipart
\`\`\`

**⚠️ Crucial Model Setup:**
Due to file size limits, the fine-tuned T5 weights are not included in this repository. 
1. Create a folder named `saved_model` inside the `backend` directory.
2. Place your fine-tuned `config.json`, `pytorch_model.bin`, and tokenization files inside this folder.

Start the server:
\`\`\`bash
uvicorn main:app --reload
\`\`\`

### 3. Frontend Setup (React)
Open a new terminal, navigate to the frontend directory, and start the development server:
\`\`\`bash
cd frontend
npm install
npm run dev
\`\`\`

## 🎮 How to Use
1. Open `http://localhost:5173` in your browser.
2. Upload a valid match data JSON file (e.g., `sample_match.json`).
3. Select your commentator persona.
4. Click **Start Live Stream** and watch the AI broadcast unfold!