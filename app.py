import os
import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage

# ------------------ Config ------------------
load_dotenv()
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    st.error("Please set GROQ_API_KEY in your .env")
    st.stop()

# ------------------ Small KB ------------------
CAREER_KB = {
    "coding": [
        "Software Developer - Build applications, websites, or software systems.",
        "Data Scientist - Analyze data to generate insights and predictions.",
        "AI/ML Engineer - Develop AI models and machine learning solutions."
    ],
    "art": [
        "Graphic Designer - Create visual content for print and digital media.",
        "Animator - Bring characters and visuals to life in films or games.",
        "Interior Designer - Design functional and aesthetic indoor spaces."
    ],
    "helping people": [
        "Teacher - Educate students and guide their learning.",
        "Counselor - Assist individuals with career or personal decisions.",
        "Social Worker - Support communities and vulnerable groups."
    ],
    "business": [
        "Entrepreneur - Start and manage businesses.",
        "Business Analyst - Improve company processes and strategies.",
        "Marketing Manager - Plan and execute marketing campaigns."
    ]
}

def lookup_kb(user_input):
    """Simple keyword lookup in KB; returns formatted bullet list or None."""
    user_input_lower = user_input.lower()
    results = []
    for key, careers in CAREER_KB.items():
        if key in user_input_lower:
            results.extend(careers)
    return results if results else None

# ------------------ LLM factory ------------------
def get_llm():
    return ChatGroq(
        model_name="meta-llama/llama-4-maverick-17b-128e-instruct",
        groq_api_key=GROQ_API_KEY,
        temperature=0.2,
        streaming=True
    )

# ------------------ Streamed generator ------------------
def stream_career_advice(user_input, history_messages):
    """
    Yields incremental partial responses (strings).
    history_messages: list of dicts {'role': 'user'|'assistant', 'content': str}
    """
    # 1) KB check - deterministic answer
    kb = lookup_kb(user_input)
    if kb:
        formatted = "\n".join(f"- {c}" for c in kb)
        yield formatted
        return

    # 2) Build conversation history string from session messages (dicts)
    history_lines = []
    for m in history_messages:
        role = m.get("role", "")
        content = m.get("content", "")
        if role == "user":
            history_lines.append(f"User: {content}")
        else:
            history_lines.append(f"Assistant: {content}")
    history_str = "\n".join(history_lines)

    # 3) Compose prompt (career + education + off-topic fallback)
    prompt = f"""
You are a professional career and education advisor. Use the conversation history and user's input to provide relevant career guidance and/or educational pathways (degrees, certifications, courses, skills).

Conversation history:
{history_str}

User Input: {user_input}

Instructions:
- Provide 3 clear suggestions. If the user asks about careers, give job roles with short descriptions.
- If the user asks about education, suggest degrees/certifications/courses and brief rationales.
- If the input is NOT related to careers or education, reply exactly:
  "I can only help with career and educational advice. Could you please rephrase your question?"
- Do NOT invent facts; be concise and structured (prefer numbered list).
"""

    # 4) Stream tokens from Groq
    llm = get_llm()
    partial = ""
    # llm.stream returns a generator of chunks; iterate and yield partial text.
    for chunk in llm.stream([HumanMessage(content=prompt)]):
        token = getattr(chunk, "content", None)
        if token is None:
            token = str(chunk)
        partial += token
        yield partial

# ------------------ Streamlit UI ------------------
st.set_page_config(page_title="Career & Education Advisor", page_icon="🎓")
st.title("Career & Education Advisor ")

# Initialize messages as list of dicts
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Reset button
if st.button("Reset Conversation"):
    st.session_state["messages"] = []
    st.experimental_rerun()

# Display history
for msg in st.session_state["messages"]:
    role = msg.get("role")
    content = msg.get("content")
    if role == "user":
        st.markdown(f"**You:** {content}")
    else:
        st.markdown(f"**Advisor:** {content}")

# Input widget (use chat_input for nicer UX if available)
user_input = st.chat_input("Enter your interests, skills, or education...")

if user_input:
    # 1) Append and show user message
    st.session_state["messages"].append({"role": "user", "content": user_input})
    st.markdown(f"**You:** {user_input}")

    # 2) Stream response into a container
    response_container = st.empty()
    final_text = ""
    for partial in stream_career_advice(user_input, st.session_state["messages"]):
        # show partial; keep the latest
        response_container.markdown(f"**Advisor:** {partial}")
        final_text = partial

    # 3) Save assistant reply
    st.session_state["messages"].append({"role": "assistant", "content": final_text})