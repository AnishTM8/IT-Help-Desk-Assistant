import chromadb
from google import genai
import streamlit as st

st.set_page_config(
    page_title="IT Helpdesk Assistant",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

@st.cache_resource
def load_clients():
    ai_client = genai.Client()
    db_client = chromadb.PersistentClient(path="./chroma_db")
    collection = db_client.get_collection(name="helpdesk_tickets")
    return ai_client, collection

ai_client, collection = load_clients()

# Developer controls tucked in the collapsed sidebar
with st.sidebar:
    st.header("Developer Settings")
    distance_threshold = st.slider("Sensitivity (Max Distance)", 0.5, 2.0, 1.25, 0.05)
    n_results = st.slider("Similar Tickets to Check", 1, 5, 3)
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Clean Header
st.title("💬 IT Helpdesk Assistant")
st.caption("Describe an issue or ask a follow-up question based on past IT fixes.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

def confidence_label(distance: float) -> str:
    if distance < 1.0:
        return "🟢 Strong match"
    elif distance < 1.25:
        return "🟡 Partial match"
    return "🟠 Loose match"

def render_tickets(tickets: list):
    if not tickets:
        return
    with st.expander("View similar past tickets"):
        for i, t in enumerate(tickets):
            st.markdown(f"**{t['source'].replace('_', ' ').title()}** · {confidence_label(t['distance'])}")
            st.write(t["doc"])
            if i < len(tickets) - 1:
                st.divider()

def process_query(user_text: str):
    st.session_state.messages.append({"role": "user", "content": user_text})

    # Catch orphaned follow-ups on the first turn (no prior context)
    if len(st.session_state.messages) == 1:
        follow_up_phrases = [
            "step 1", "step 2", "step 3", "that didn't work",
            "still didn't work", "what's next", "what next",
            "didn't fix", "still broken", "still not working"
        ]
        lowered = user_text.lower()
        if any(phrase in lowered for phrase in follow_up_phrases) and len(lowered.split()) < 15:
            reply = (
                "There's no earlier troubleshooting session to continue from. "
                "Briefly describe the issue you're having (e.g., VPN disconnecting, "
                "printer offline, or MFA login error) and I'll walk through the fix."
            )
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()

    with st.spinner("Looking up past fixes..."):
        results = collection.query(
            query_texts=[user_text],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )
        best_distance = results["distances"][0][0]

        # Guardrail: only block on the FIRST turn so short follow-ups still work
        if best_distance > distance_threshold and len(st.session_state.messages) == 1:
            reply = (
                "I couldn't find any past IT tickets that match this closely. "
                "Try rephrasing the issue with a few more details."
            )
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()

        # Build ticket list & context
        tickets = []
        context_blocks = []
        for i in range(len(results["documents"][0])):
            src = results["metadatas"][0][i]["source"]
            dist = results["distances"][0][i]
            doc = results["documents"][0][i]
            tickets.append({"source": src, "distance": dist, "doc": doc})
            context_blocks.append(f"--- MATCH #{i+1} ({src}) ---\n{doc}")
        context = "\n\n".join(context_blocks)

        # Include recent chat history for multi-turn awareness
        history_text = "\n".join(
            f"{m['role'].upper()}: {m['content']}"
            for m in st.session_state.messages[-6:]
        )

        prompt = f"""You are a concise, matter-of-fact IT Helpdesk technician.
Use the conversation history and past tickets below to identify the likely cause, then provide clear, step-by-step troubleshooting directions.

Tone & Rules:
- Be direct and professional. Skip greetings, filler, and cheerleading (no "Hey there!", "I'd be happy to help!", or exclamation marks).
- Start immediately with the cause or Step 1.
- Do NOT just summarize ticket notes—translate them into real instructions (e.g., where to click, what settings to open, what to reset).
- Only cite a ticket if its Summary/Description actually relates to the user's issue. If the retrieved tickets are unrelated, say so briefly and provide standard IT troubleshooting steps without citing unrelated ticket IDs.
- If a step requires an IT admin (like a backend role sync), state "Contact IT to..." directly.
- Mention relevant ticket IDs briefly as citations (e.g. [ticket_159]).
- Ask at most 1 brief follow-up question at the end only if needed.

--- CONVERSATION HISTORY ---
{history_text}

--- SIMILAR PAST TICKETS ---
{context}
"""

        models_to_try = ["gemini-3.5-flash-lite", "gemini-helium"]
        response = None
        for model_name in models_to_try:
            try:
                response = ai_client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                break
            except Exception:
                continue

    if response:
        st.session_state.messages.append({
            "role": "assistant",
            "content": response.text,
            "badge": confidence_label(best_distance),
            "tickets": tickets,
        })
    else:
        st.session_state.messages.append({
            "role": "assistant",
            "content": "The assistant is busy right now—please try again in a moment.",
        })

    # Rerun once so the history loop renders everything cleanly with NO duplicates
    st.rerun()

# Show quick examples only before the conversation starts
if not st.session_state.messages:
    st.write("**Quick examples:**")
    col1, col2, col3 = st.columns(3)
    if col1.button("🌐 VPN disconnecting", use_container_width=True):
        process_query("VPN keeps disconnecting")
    if col2.button("🖨️ Printer not working", use_container_width=True):
        process_query("printer not working")
    if col3.button("🔑 Login / MFA issue", use_container_width=True):
        process_query("can't sign in, MFA issue")

# Render existing chat history (single source of truth -> no duplicates)
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("badge"):
            st.caption(msg["badge"])
        st.markdown(msg["content"])
        if msg.get("tickets"):
            render_tickets(msg["tickets"])

# Chat input pinned to the bottom
if prompt := st.chat_input("Describe what's going wrong or ask a follow-up..."):
    process_query(prompt)