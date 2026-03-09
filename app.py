import streamlit as st
import subprocess
import os
import nbformat
import re
from langchain_ollama import OllamaLLM
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import tool
from langchain.memory import ConversationBufferMemory
from langchain import hub
from langchain_community.callbacks import StreamlitCallbackHandler

# Environment Settings
os.environ["LANGCHAIN_TRACING_V2"] = "false"

st.set_page_config(page_title="GWS AI Executive Agent", layout="wide", page_icon="✉️")
st.title("✉️ Google Workspace AI Executive Assistant")
st.markdown("---")

# --- 🛠️ AI AGENT TOOLS ---

@tool
def google_drive_list(query: str = ""):
    """Lists files from Google Drive using the GWS CLI."""
    cmd = "gws drive files list"
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True, encoding='utf-8', errors='replace', timeout=30)
        return result.stdout[:3000]
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def gmail_triage(query: str = ""):
    """Provides a summary of recent emails (sender, subject, date)."""
    cmd = "gws gmail +triage"
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True, encoding='utf-8', errors='replace', timeout=40)
        return result.stdout[:4000]
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def gmail_send_email(input_string: str):
    """
    Sends an email directly.
    Input format: recipient=... , subject=... , body=...
    Used for direct communication as requested by the user.
    """
    # Parse fields using Regex for robustness
    recipient = re.search(r'recipient\s*[=:]\s*["\']?([^"\',]+)', input_string)
    subject = re.search(r'subject\s*[=:]\s*["\']?([^"\',]+)', input_string)
    body = re.search(r'body\s*[=:]\s*(.+)', input_string, re.DOTALL)

    if not (recipient and subject and body):
        return "Error: Missing required fields (recipient, subject, body)."

    r_val = recipient.group(1).strip()
    s_val = subject.group(1).strip()
    b_val = body.group(1).strip()

    # Sanitize inputs for Windows Shell/PowerShell execution
    clean_s = s_val.replace('"', '').replace("'", "")
    clean_b = b_val.replace('"', '').replace("'", "").replace('\n', ' ').replace('\\n', ' ')

    # Execute the command using the GWS +send helper
    cmd = f'gws gmail +send --to "{r_val}" --subject "{clean_s}" --body "{clean_b}"'
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True, encoding='utf-8', timeout=30)
        if result.returncode == 0:
            return f"SUCCESS: Email sent to {r_val}."
        return f"CLI_ERROR: {result.stderr}"
    except Exception as e:
        return f"SYSTEM_ERROR: {str(e)}"

@tool
def gmail_create_draft(input_string: str):
    """
    Creates an email draft in Gmail.
    Useful for preparing responses that require user review.
    """
    recipient = re.search(r'recipient\s*[=:]\s*["\']?([^"\',]+)', input_string)
    subject = re.search(r'subject\s*[=:]\s*["\']?([^"\',]+)', input_string)
    body = re.search(r'body\s*[=:]\s*(.+)', input_string, re.DOTALL)

    if not (recipient and subject and body):
        return "Error: Missing required fields."

    r_val = recipient.group(1).strip()
    s_val = subject.group(1).strip()
    b_val = body.group(1).strip()

    # Create draft using the users.drafts.create API path structure
    raw_email = f"To: {r_val}\\nSubject: {s_val}\\n\\n{b_val}"
    cmd = f'gws gmail users drafts create --user-id me --message-raw "{raw_email}"'
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True, encoding='utf-8', timeout=30)
        if result.returncode == 0:
            return "SUCCESS: Draft created successfully."
        return f"CLI_ERROR: {result.stderr}"
    except Exception as e:
        return f"SYSTEM_ERROR: {str(e)}"

# --- 🧠 AGENT ARCHITECTURE ---

if "memory" not in st.session_state:
    st.session_state.memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# Initializing the LLM (Qwen 2.5 Coder via Ollama)
llm = OllamaLLM(model="qwen2.5-coder:14b", temperature=0.1)

# Pulling the React Chat prompt template from LangChain Hub
try:
    prompt = hub.pull("hwchase17/react-chat")
except Exception as e:
    st.error(f"Failed to pull prompt from Hub: {e}")
    st.stop()

# Tool list for the Agent
tools = [google_drive_list, gmail_triage, gmail_send_email, gmail_create_draft]

# Constructing the React Agent
agent = create_react_agent(llm, tools, prompt)
agent_executor = AgentExecutor(
    agent=agent, 
    tools=tools, 
    memory=st.session_state.memory, 
    verbose=True, 
    handle_parsing_errors=True,
    max_iterations=6
)

# --- 🖥️ STREAMLIT UI ---

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input handling
if user_query := st.chat_input("How can I assist you with Google Workspace today?"):
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        # Display Agent's thought process in Streamlit
        st_callback = StreamlitCallbackHandler(st.container())
        try:
            response = agent_executor.invoke({"input": user_query}, {"callbacks": [st_callback]})
            final_answer = response.get("output", "Action completed.")
            st.markdown(final_answer)
            st.session_state.messages.append({"role": "assistant", "content": final_answer})
        except Exception as e:
            st.error(f"Error executing agent: {str(e)}")