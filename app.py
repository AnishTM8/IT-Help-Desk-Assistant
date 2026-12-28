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

# Optional developer controls tucked away in the collapsed sidebar
with st.sidebar:
    st.header("Developer Settings")
    distance_threshold = st.slider("Sensitivity (Max Distance)", 0.5, 2.0, 1.45, 0.05)
    n_results = st.slider("Similar Tickets to Check", 1, 5, 3)

# Clean Header
st.title("💬 IT Helpdesk Assistant")
st.caption("Describe what's going wrong and get step-by-step troubleshooting based on past fixes.")

# Quick-start example buttons
st.write("**Quick examples:**")
col1, col2, col3 = st.columns(3)
example_clicked = None
if col1.button("🌐 VPN disconnecting", use_container_width=True):
    example_clicked = "VPN keeps disconnecting"
if col2.button("🖨️ Printer not working", use_container_width=True):
    example_clicked = "printer not working"
if col3.button("🔑 Login / MFA issue", use_container_width=True):
    example_clicked = "can't sign in, MFA issue"

# Main input box
default_text = example_clicked if example_clicked else ""
ticket = st.text_input(
    "What issue are you running into?",
    value=default_text,
    placeholder="Type a short description, e.g. 'My laptop won't connect to Wi-Fi'",
)

run_search = st.button("Get Help", type="primary", use_container_width=True) or bool(example_clicked)

def confidence_label(distance: float) -> str:
    if distance < 1.0:
        return "🟢 Strong match"
    elif distance < 1.25:
        return "🟡 Partial match"
    return "🟠 Loose match"

if run_search:
    if not ticket.strip():
        st.warning("Type a quick description of the issue first.")
        st.stop()

    with st.spinner("Looking up past fixes..."):
        results = collection.query(
            query_texts=[ticket],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        best_distance = results["distances"][0][0]

        if best_distance > distance_threshold:
            st.info(
                "I couldn't find any past IT tickets that match this closely. "
                "Try rephrasing the issue with a few more details."
            )
            st.stop()

        context_blocks = []
        for i in range(len(results["documents"][0])):
            src = results["metadatas"][0][i]["source"]
            doc = results["documents"][0][i]
            context_blocks.append(f"--- MATCH #{i+1} ({src}) ---\n{doc}")
        context = "\n\n".join(context_blocks)

        prompt = f"""You are a friendly, experienced IT Helpdesk technician.
The user described an IT issue (it may be short or contain a typo).
Give clear, easy-to-follow troubleshooting steps in plain English based ONLY on the similar past tickets below.
Mention the ticket ID naturally (e.g. [ticket_123]).
Only reply "No relevant past tickets found." if the past tickets are about a completely different topic (not IT/tech support).

{context}

--- NEW ISSUE ---
{ticket}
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
        with st.container(border=True):
            st.markdown(f"### Suggested Fix  \n{confidence_label(best_distance)}")
            st.markdown(response.text)

        with st.expander("View similar past tickets"):
            for i in range(len(results["documents"][0])):
                src = results["metadatas"][0][i]["source"]
                dist = results["distances"][0][i]
                doc = results["documents"][0][i]
                st.markdown(f"**{src.replace('_', ' ').title()}** · {confidence_label(dist)}")
                st.write(doc)
                if i < len(results["documents"][0]) - 1:
                    st.divider()
    else:
        st.error("The assistant is busy right now—please try again in a moment.")