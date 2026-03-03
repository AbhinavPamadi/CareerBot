# Career & Education Advisor (CareerBot)

An AI-powered Career & Education Advisor built using **Streamlit**, **Groq LLMs**, and **LangChain**.

This app provides:
- Career suggestions
- Educational pathways
- Skill recommendations
- Structured AI-driven guidance
- Deterministic keyword-based suggestions (small knowledge base)

---

## Tech Stack

- UI: Streamlit  
- LLM Provider: Groq  
- Framework: LangChain  
- Model: meta-llama/llama-4-maverick-17b-128e-instruct  

---

## Features

- Interactive chat-style interface  
- Streaming AI responses (real-time token streaming)  
- Built-in mini career knowledge base (fast keyword lookup)  
- Context-aware conversation history  
- Education + Career focused prompt guardrails  
- Off-topic protection fallback  

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AbhinavPamadi/CareerBot.git
cd CareerBot
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create a .env file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the Application

```bash
streamlit run app.py
```
The app will open in your browser automatically.

