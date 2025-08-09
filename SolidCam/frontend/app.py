import streamlit as st
import requests

# App config
st.set_page_config(page_title="SolidCAM Assistant", page_icon="🤖")

# CSS for chat bubbles
st.markdown("""
<style>
    .user-bubble {
        padding: 10px;
        border-radius: 15px 15px 0 15px;
        margin: 5px 0;
        max-width: 80%;
        margin-left: auto;
    }
    .bot-bubble {
        padding: 10px;
        border-radius: 15px 15px 15px 0;
        margin: 5px 0;
        max-width: 80%;
        margin-right: auto;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# Sidebar for settings
with st.sidebar:
    st.title("Settings")
    backend_url = st.text_input(
        "Backend URL", 
        value="http://localhost:5000",
        help="URL where your Flask API is running"
    )
    st.divider()
    st.caption("Current session: " + (st.session_state.session_id or "Not started"))

# Chat interface
st.title("SolidCAM Sales Assistant")

# Display chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bot-bubble">{msg["content"]}</div>', unsafe_allow_html=True)

# Input area
if prompt := st.chat_input("Ask about SolidCAM features, pricing, or resellers"):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Call Flask backend
    response = requests.post(
        f"{backend_url}/chat",
        json={
            "message": prompt,
            "session_id": st.session_state.session_id
        }
    )
    
    if response.status_code == 200:
        bot_response = response.json().get("response", "Sorry, I didn't understand that.")
        
        # Update session ID if this is a new conversation
        if not st.session_state.session_id:
            st.session_state.session_id = response.json().get("session_id")
        
        # Add bot response to history
        st.session_state.messages.append({"role": "assistant", "content": bot_response})
        
        # Rerun to update display
        st.rerun()
    else:
        st.error(f"Error contacting API: {response.text}")

# Debug view (optional)
with st.expander("Debug: Show session state"):
    st.json(st.session_state)