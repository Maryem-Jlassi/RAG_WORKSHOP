import streamlit as st
from chat import get_response

# ============================================
# 🎨 STREAMLIT INTERFACE
# ============================================
st.set_page_config(
    page_title="🌊 Marino Chatbot",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Header
st.title("🌊 Marino")
st.subheader("Marine Ecosystems Expert")
st.markdown("*Ask me anything about marine life, conservation, and oceans!*")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🌊" if message["role"] == "assistant" else "👤"):
        st.markdown(message["content"])

user_input = st.chat_input("Ask about marine ecosystems...")

if user_input:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Display user message
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)
    
    # Generate response with spinner
    with st.chat_message("assistant", avatar="🌊"):
        with st.spinner("🌊 Marino is thinking..."):
            response = get_response(user_input, st.session_state.messages)
            st.markdown(response)
    
    # Add assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": response})