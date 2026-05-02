import streamlit as st
from modules.crawler import crawl_help_site
from modules.vector_store import create_or_load_vector_store
from modules.qa_engine import QAEngine

st.set_page_config(page_title="AI Helpdesk Agent", page_icon="🤖", layout="wide")

# Session states for conversation
if "messages" not in st.session_state:
    st.session_state.messages = []

if "qa_engine" not in st.session_state:
    st.session_state.qa_engine = None

def initialize_agent():
    with st.spinner("Crawling and indexing the help site..."):
        docs = crawl_help_site(st.session_state["help_url"])
        if not docs:
            st.error("No documentation found.")
            return
        vector_store = create_or_load_vector_store(docs)
        st.session_state.qa_engine = QAEngine(vector_store)
        st.success("Agent is ready! Start chatting.")

# Sidebar setup
st.sidebar.title("🧠 Help Site Configuration")
st.sidebar.markdown("Enter a base URL to crawl and ask questions.")

help_url_input = st.sidebar.text_input("Help Website URL", placeholder="https://example.com/help")

if st.sidebar.button("🔍 Start Crawling"):
    if help_url_input:
        st.session_state["help_url"] = help_url_input
        initialize_agent()
    else:
        st.sidebar.error("Please enter a valid URL.")

# Main UI
st.title("🤖 AI Helpdesk Assistant")

col1, col2 = st.columns([4, 1])
with col1:
    st.markdown("Ask questions based on the help documentation crawled from the provided URL.")
with col2:
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if st.session_state.qa_engine:
    # Render chat history
    for msg in st.session_state.messages:
        role = "assistant" if msg["role"] == "bot" else "user"
        with st.chat_message(role):
            st.markdown(msg["text"])

    if user_input := st.chat_input("💬 Ask your question..."):
        # 1. Display user message
        st.session_state.messages.append({"role": "user", "text": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # 2. Get the answer
        history = st.session_state.messages[:-1]
        
        with st.chat_message("assistant"):
            with st.spinner("Searching docs..."):
                answer_generator, sources = st.session_state.qa_engine.answer_question(
                    user_input, 
                    chat_history=history,
                    stream=True
                )
            
            # 3. Stream the answer
            answer_text = st.write_stream(answer_generator)
            
            # 4. Append sources if they exist
            if sources:
                source_str = "\n\n📚 **Sources:**\n" + "\n".join(f"- [{src}]({src})" for src in sources)
                st.markdown(source_str)
                full_response = answer_text + source_str
            else:
                full_response = answer_text
                
        # 5. Save bot response to history
        st.session_state.messages.append({"role": "bot", "text": full_response})

else:
    st.info("Please crawl a help site to activate the assistant.")
