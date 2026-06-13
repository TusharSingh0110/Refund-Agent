# 🤖 RefundAI: Agentic Customer Support System

RefundAI is an intelligent, web-based customer support agent built with Python and LangGraph. It automates e-commerce refund requests by evaluating customer input against a strict company policy and executing mock database transactions.

## ✨ Features
* **Stateful Agent Workflow:** Uses LangGraph to manage the agent's reasoning loop (Thinking → Tool Invocation → Policy Verification → Action).
* **RAG & Policy Enforcement:** Strictly follows predefined business logic (e.g., denying returns past 30 days, rejecting digital goods, approving damaged items).
* **Mock CRM Integration:** Uses function calling to query a mock database of 15 unique customer profiles and their order histories.
* **Dual Interface UI:** * **Customer View:** A clean, responsive chat interface.
  * **Admin Dashboard:** A real-time log that exposes the agent's internal reasoning, tool calls, and payload results.

## 🛠️ Tech Stack
* **Backend:** Python, Flask
* **AI Orchestration:** LangGraph, LangChain (`langchain-groq`)
* **LLM:** Meta Llama 3 (via Groq API)
* **Frontend:** HTML5, Vanilla CSS (Dark Theme), Vanilla JavaScript

## 📂 Project Structure
\`\`\`text
RefundAI-App/
├── agent.py       # Flask backend, LangGraph state machine, and tool definitions
├── index.html     # Frontend UI (Chat & Admin logs)
├── style.css      # Dark-theme styling
└── README.md      # Project documentation
\`\`\`

## 🚀 Installation & Setup

**1. Clone the repository:**
\`\`\`bash
git clone https://github.com/YOUR_USERNAME/RefundAI.git
cd RefundAI
\`\`\`

**2. Install dependencies:**
\`\`\`bash
pip install flask requests langgraph langchain-groq langchain-core
\`\`\`

**3. Set your API Key:**
Get a free API key from [Groq Console](https://console.groq.com/keys). Set it in your terminal before running the app:

*For Windows:*
\`\`\`bash
set GROQ_API_KEY=gsk_your_actual_api_key_here
\`\`\`
*For Mac/Linux:*
\`\`\`bash
export GROQ_API_KEY="gsk_your_actual_api_key_here"
\`\`\`

**4. Run the application:**
\`\`\`bash
python agent.py
\`\`\`

**5. View the App:**
Open your browser and navigate to `http://127.0.0.1:5000`

## 🧪 How to Test
Try playing the role of different customers in the chat interface. Here are a few test cases based on the mock CRM:

1. **Standard Refund:** *"Hi, I'm Priya (priya@gmail.com). I want to return my headphones."* (Should approve)
2. **Digital Good Denial:** *"I am Deepa (deepa@gmail.com). I'd like a refund for my eBook."* (Should deny per Rule 2)
3. **Damaged Item Override:** *"My name is Arjun (arjun@gmail.com) and my speaker arrived broken."* (Should approve per Rule 3)
4. **Time-Limit Denial:** *"Hey, rahul@yahoo.com here. Can I return my shoes?"* (Should deny, order is >30 days old)
