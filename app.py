import streamlit as st
import os
import json
import base64
from openai import OpenAI # type: ignore
from datetime import datetime
from duckduckgo_search import DDGS

# --- PASSWORD PROTECTION GATE ---
def check_password():
    """Returns True if the user had the correct password, or if no password is configured."""
    correct_password = st.secrets.get("APP_PASSWORD", None)
    if not correct_password:
        return True

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    # Show login screen
    st.title("🔒 Private Access Required")
    user_password = st.text_input("Enter password to access your Personal Chat:", type="password")
    if st.button("Login"):
        if user_password == correct_password:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("❌ Incorrect Password")
    return False

# Stop execution if password protection is active and user is not authenticated
if not check_password():
    st.stop()

# --- CONFIGURATION (Safe for Local & Cloud) ---
# Streamlit looks inside '.streamlit/secrets.toml' locally, 
# and looks at your Streamlit Cloud Secrets dashboard when deployed.
API_BASE_URL = st.secrets.get("API_BASE_URL", "http://localhost:3001/v1")
API_KEY = st.secrets.get("API_KEY", "freellmapi-placeholder")
HISTORY_FILE = "chat_history.json"

st.set_page_config(page_title="FreeLLMAPI Chat Hub", page_icon="🤖", layout="wide")

# --- INITIALIZE CLIENT ---
# Uses variables instead of hardcoded strings so it dynamically adapts to web URLs
client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)

# --- LOAD/SAVE HISTORY FUNCTIONS ---
def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

# --- WEB SEARCH HELPER ---
def search_web(query, max_results=3):
    results_context = ""
    sources = []
    try:
        with DDGS() as ddgs:
            search_results = list(ddgs.text(query, max_results=max_results))
            if search_results:
                results_context = "\n\n=== WEB SEARCH RESULTS ===\n"
                for idx, r in enumerate(search_results, 1):
                    title = r.get("title", "No Title")
                    link = r.get("href", "")
                    body = r.get("body", "")
                    results_context += f"[{idx}] Source: {title}\nURL: {link}\nInformation: {body}\n\n"
                    sources.append({"title": title, "url": link})
                results_context += "===========================\nInstructions: Use the Web Search Results above to provide an accurate, grounded, up-to-date answer. Cite your sources using numbers like [1], [2] if referencing them.\n"
    except Exception as e:
        results_context = f"\n\n[System: Tried performing a web search but encountered an error: {str(e)}]\n"
    return results_context, sources

# --- STATE MANAGEMENT ---
if "history" not in st.session_state:
    st.session_state.history = load_history()

if "current_session" not in st.session_state:
    if st.session_state.history:
        st.session_state.current_session = list(st.session_state.history.keys())[0]
    else:
        st.session_state.current_session = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.history[st.session_state.current_session] = []

# --- INITIALIZE DEFAULT VARIABLES ---
selected_model = "auto"  # Default model

# --- SIDEBAR: CHAT HISTORY & MANAGEMENT ---
with st.sidebar:
    st.title("🤖 FreeLLMAPI Hub")
    st.subheader("Model Configuration")
    
    # Model Selection
    model_options = ["auto", "gpt-4o", "claude-3-5-sonnet", "gemini-1.5-pro", "llama-3"]
    selected_model = st.selectbox("Select Model:", model_options, index=0)
    
    # Web Search Feature Toggle
    st.write("---")
    st.subheader("Capabilities")
    web_search_enabled = st.toggle("Enable Web Search 🌐", value=False, help="Allows the assistant to browse the web for up-to-date answers.")
    
    st.write("---")
    st.subheader("Chat Sessions")
    
    # New Chat Button
    if st.button("➕ New Chat Thread", use_container_width=True):
        new_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.history[new_id] = []
        st.session_state.current_session = new_id
        save_history(st.session_state.history)
        st.rerun()
        
    # List previous sessions
    for session_id in list(st.session_state.history.keys()):
        messages = st.session_state.history[session_id]
        
        if messages:
            first_msg = messages[0]["content"]
            if isinstance(first_msg, list):
                text_content = next((item["text"] for item in first_msg if item.get("type") == "text"), "🖼️ Image Upload")
                label = text_content[:25] + "..."
            else:
                label = str(first_msg)[:25] + "..."
        else:
            label = f"📅 {session_id}"
        
        col1, col2 = st.columns([0.85, 0.15])
        with col1:
            if st.button(label, key=f"sel_{session_id}", use_container_width=True):
                st.session_state.current_session = session_id
                st.rerun()
        with col2:
            if st.button("🗑️", key=f"del_{session_id}"):
                del st.session_state.history[session_id]
                save_history(st.session_state.history)
                if st.session_state.current_session == session_id:
                    st.session_state.current_session = list(st.session_state.history.keys())[0] if st.session_state.history else None
                st.rerun()

# --- MAIN CHAT INTERFACE ---
st.title("💬 Chat Assistant")
st.caption(f"Connected to local instance via model: **{selected_model}**")

# Get active session messages
if st.session_state.current_session:
    active_messages = st.session_state.history[st.session_state.current_session]
else:
    active_messages = []

# Display message history
for msg in active_messages:
    with st.chat_message(msg["role"]):
        if isinstance(msg["content"], list):
            for element in msg["content"]:
                if element["type"] == "text":
                    # Hide internal search payloads to keep chat clean
                    clean_text = element["text"].split("\n\n=== WEB SEARCH RESULTS ===")[0]
                    st.markdown(clean_text)
                elif element["type"] == "image_url":
                    image_url_obj = element.get("image_url")
                    image_url = image_url_obj.get("url") if isinstance(image_url_obj, dict) else None
                    if image_url and "," in image_url:
                        b64_data = image_url.split(",")[1]
                        st.image(base64.b64decode(b64_data), width=300)
                    elif image_url:
                        st.image(image_url, width=300)
        else:
            clean_text = str(msg["content"]).split("\n\n=== WEB SEARCH RESULTS ===")[0]
            st.markdown(clean_text)

# --- ATTACHMENTS (Images / Documents) ---
with st.expander("📎 Attach Media or Files"):
    uploaded_image = st.file_uploader("Upload an Image (Vision Models)", type=["png", "jpg", "jpeg"])
    uploaded_file = st.file_uploader("Upload a text file/document", type=["txt", "md", "py", "json"])

# --- CHAT INPUT & EXECUTION ---
if prompt := st.chat_input("Type your message here..."):
    if not st.session_state.current_session:
        st.session_state.current_session = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.history[st.session_state.current_session] = []

    # Initialize tracking variables safely
    user_content = []
    final_api_prompt = prompt
    uploaded_image = None
    uploaded_file = None
    bytes_data = None
    
    # Process text document attachment if it exists
    if uploaded_file:
        file_contents = uploaded_file.read().decode("utf-8")
        final_api_prompt = f"Context from uploaded file ({uploaded_file.name}):\n{file_contents}\n\nUser prompt: {prompt}"
    
    # Process image attachment if it exists
    if uploaded_image:
        image_bytes = uploaded_image.read()
        b64_image = base64.b64encode(image_bytes).decode("utf-8")
        bytes_data = b64_image
        user_content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_image}"}}
        ]
    else:
        user_content = [{"type": "text", "text": prompt}]
    
    # Add user message to chat history
    active_messages.append({"role": "user", "content": user_content})
    save_history(st.session_state.history)
    
    # Display user message
    with st.chat_message("user"):
        if isinstance(user_content, list):
            for element in user_content:
                if element["type"] == "text":
                    st.markdown(element["text"])
                elif element["type"] == "image_url":
                    image_url_obj = element.get("image_url")
                    image_url = image_url_obj.get("url") if isinstance(image_url_obj, dict) else None
                    if image_url and "," in image_url:
                        b64_data = image_url.split(",")[1]
                        st.image(base64.b64decode(b64_data), width=300)
                    elif image_url:
                        st.image(image_url, width=300)
        else:
            st.markdown(str(user_content))
    
    # Prepare API request
    api_messages = []
    for msg in active_messages:
        if msg["role"] == "user":
            api_messages.append({"role": "user", "content": msg["content"]})
        else:
            api_messages.append({"role": "assistant", "content": msg["content"]})
    
    # Add web search results if enabled
    search_results = ""
    if web_search_enabled:
        search_results, sources = search_web(prompt)
        if search_results:
            final_api_prompt = final_api_prompt + search_results
    
    # Update the last user message with web search context if needed
    if web_search_enabled and search_results:
        api_messages[-1]["content"] = final_api_prompt
    
    # Call API and get response
    try:
        with st.chat_message("assistant"):
            col1, col2 = st.columns([0.9, 0.1])
            with col1:
                message_placeholder = st.empty()
            with col2:
                pause_button = st.button("⏸", key="pause_btn", help="Pause response")
            
            assistant_response = ""
            
            with st.spinner("Thinking..."):
                response = client.chat.completions.create(
                    model=selected_model,
                    messages=api_messages,
                    stream=True,
                    temperature=0.7
                )
                
                for chunk in response:
                    # Check if pause button was clicked
                    if pause_button:
                        message_placeholder.markdown(assistant_response + " ⏸ *[Paused]*")
                        break
                    
                    # Safely verify that choices list is not empty before accessing index 0
                    if hasattr(chunk, 'choices') and chunk.choices:
                        delta = chunk.choices[0].delta
                        if hasattr(delta, 'content') and delta.content:
                            assistant_response += delta.content
                            message_placeholder.markdown(assistant_response)
            
            # Save assistant response
            active_messages.append({"role": "assistant", "content": assistant_response})
            save_history(st.session_state.history)
    
    except Exception as e:
        st.error(f"Error communicating with API: {str(e)}\n\nMake sure the FreeLLM API server is running at {API_BASE_URL}")