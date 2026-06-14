# AI-chat-Interface
🤖 Personal AI Chat Hub

A secure, beautiful, and fully responsive hybrid AI Chat Interface built with Streamlit.

This repository houses the frontend interface of a hybrid architecture. The client-side UI is hosted in the cloud (Streamlit Community Cloud), while the backend orchestration engine (FreeLLMAPI) runs locally on a personal machine inside Docker, bridged securely using ngrok. This approach ensures your private conversational history and expensive API keys are kept entirely on your local hard drive while letting you access your chat portal from any device on earth.

🏗️ Architecture Overview

  [ User Device (Phone/Laptop/PC) ]
                
                 
                 ▼ (Accesses Web Interface)
    ┌────────────────────────────────────────────────┐
    │             Streamlit Cloud UI                 │
    │     - Handles styling, layouts, & rendering.   │
    │     - Prompts are passed over secure HTTPS.    │
    └───────────────────────┬────────────────────────┘
            
                         ▼ (Secure Ngrok Tunnel Link)
    ┌────────────────────────────────────────────────┐
    │             Local Machine Network              │
    │  ┌──────────────────────────────────────────┐  │
    │  │        ngrok Tunnel (Port 3001)          │  │
    │  └────────────────────┬─────────────────────┘  │
    │                       │                        │
    │                       ▼                        │
    │  ┌──────────────────────────────────────────┐  │
    │  │     Dockerized FreeLLMAPI Backend        │  │
    │  │  - Manages API keys, model routing,      │  │
    │  │    and streams LLM generation safely.    │  │
    │  └──────────────────────────────────────────┘  │
    └────────────────────────────────────────────────┘


✨ Features

🔒 Password-Protected Portal: Secure login screen keeps unauthorized visitors from using your API bandwidth.

🌐 Web Search Grounding: Real-time search integration using the DuckDuckGo search api (duckduckgo_search).

📂 Local Chat History: History is maintained locally in a flat JSON database (chat_history.json), completely isolated from cloud storage tracking.

⚙️ Dynamic Configuration: Fully secure environment setup using st.secrets to prevent accidental credential leakage to public git logs.

⚡ Streaming Responses: Native chunk-by-chunk output stream for a highly responsive typing experience.

🛠️ Tech Stack

Frontend: Streamlit (Python Web App Framework)

API Bridge: OpenAI SDK Client (standardized wrapper)

Backend Pipeline: FreeLLMAPI (Docker Compose / Node.js)

Secured Ingress: ngrok (TCP/HTTP tunnel)

🚀 Local Quickstart Guide

To run this frontend locally on your system alongside your local backend:

1. Prerequisites

Ensure you have Python 3.10+ installed.

2. Clone the Repository

git clone [https://github.com/YOUR_USERNAME/personal-ai-chat.git](https://github.com/YOUR_USERNAME/personal-ai-chat.git)
cd personal-ai-chat


3. Set Up Your Environment

Create a virtual environment and install the required dependencies:

python -m venv .venv
# On Windows
.venv\Scripts\activate
# On macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt


4. Configure Your Local Secrets

Create a file named .streamlit/secrets.toml (this is ignored by .gitignore to prevent leaks):

# .streamlit/secrets.toml
API_BASE_URL = "http://localhost:3001/v1"
API_KEY = "freellmapi-your-local-key"
APP_PASSWORD = "localtestpassword"


5. Launch the Local Frontend

streamlit run app.py


☁️ Cloud Deployment Configuration

This repository is optimized for one-click deployment on Streamlit Community Cloud.

Setup Secrets

When deploying, open Advanced Settings -> Secrets in the Streamlit Dashboard and configure your secure variables:

API_BASE_URL = "[https://your-active-ngrok-subdomain.ngrok-free.dev/v1](https://your-active-ngrok-subdomain.ngrok-free.dev/v1)"
API_KEY = "freellmapi-your-decrypted-local-key"
APP_PASSWORD = "your-custom-production-password"


Because your code dynamically pulls from st.secrets.get(), you can update your ngrok address in the Streamlit Cloud dashboard whenever you reboot your local instance without editing your source code!

🛡️ Security Best Practices Included

No Hardcoded Credentials: Real API keys are completely separated from app.py.

Robust Gitignore: Virtual environments (.venv/), chat history datasets (chat_history.json), and local configurations (.streamlit/secrets.toml) are thoroughly restricted from being committed to public records.
