# PromptScope: Enterprise LLM Observatory

PromptScope is a comprehensive, open-source enterprise LLM observability and telemetry platform. It acts as a gateway between your applications and your LLM providers (OpenAI, Gemini, Anthropic), allowing you to seamlessly monitor, route, and optimize all LLM traffic.

With a stunning, dark-mode dashboard inspired by Google Gemini, PromptScope provides deep insights into cost analytics, prompt quality, semantic duplication, and overall system health.

## 🚀 Key Features

* **LLM Universal Gateway:** Route traffic to any model (OpenAI, Gemini, etc.) using a single, unified API interface.
* **Cost Analytics:** Track token usage and estimated costs in real-time across all your models and providers.
* **Quality Evaluation:** Automatically detect hallucinations, toxicity, and sentiment for every prompt and response.
* **Prompt Intelligence:** Identify semantic duplicates and overlapping prompts using integrated embeddings to reduce redundant LLM calls.
* **AI Advisor:** Get automated optimization recommendations for underperforming or expensive prompts.
* **Interactive Playground:** Test and debug your prompts directly from the built-in dashboard UI.

## 🛠 Tech Stack

* **Backend:** FastAPI (Python), SQLAlchemy, Alembic (Migrations), LiteLLM (Universal Router), SentenceTransformers (Embeddings)
* **Frontend:** React, TypeScript, Vite, Tailwind CSS, React Query
* **Database:** PostgreSQL (pgvector for semantic search)
* **Infrastructure:** Docker & Docker Compose, NGINX

## 🚦 Getting Started

PromptScope is fully containerized and incredibly easy to spin up locally.

### Prerequisites
* [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/install/)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/superbhang/PromptScope.git
   cd PromptScope
   ```

2. **Configure your API Keys:**
   Create a `.env` file in the `backend/` directory and add your LLM API keys:
   ```env
   # backend/.env
   DATABASE_URL=postgresql://postgres:postgres@db:5432/promptscope
   OPENAI_API_KEY=your_openai_key_here
   GEMINI_API_KEY=your_gemini_key_here
   # Add any other supported provider keys
   ```

3. **Start the environment:**
   ```bash
   docker compose up -d --build
   ```

4. **Access the Dashboard:**
   Open your browser and navigate to [http://localhost:3000](http://localhost:3000)

## 📡 Using the Gateway

Instead of calling OpenAI or Gemini directly from your app, you route your calls through PromptScope. 

The gateway listens at `http://localhost:3000/api/chat` (via NGINX proxy) or directly at `http://localhost:8000/chat`.

### Example Request

```bash
curl -X POST "http://localhost:3000/api/chat" \
-H "Content-Type: application/json" \
-d '{
  "model": "gemini/gemini-2.5-flash",
  "messages": [
    {
      "role": "user",
      "content": "Explain quantum computing in one sentence."
    }
  ]
}'
```

As soon as the request completes, the telemetry (tokens, cost, latency, quality scores) will immediately populate in your PromptScope dashboard!

## 🧪 Testing with the Playground

You can also test prompts without writing any code by using the built-in **Playground** page in the dashboard. Just navigate to the Playground tab, type your prompt, and view the response instantly.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request or open an Issue.

## 📄 License

This project is licensed under the MIT License.
