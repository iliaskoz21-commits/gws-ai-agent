GWS AI Executive Agent 🤖💼
An intelligent, local-first AI assistant that integrates Ollama LLMs with Google Workspace to automate email management and file operations. This project demonstrates the implementation of a ReAct Agent architecture to bridge the gap between Natural Language Processing and Cloud CLI tools.

🚀 Key Features
Local LLM Integration: Uses Qwen 2.5 Coder via Ollama for high-reasoning capabilities without data leaving the local environment.

Direct Gmail Automation: Supports direct email sending and draft creation using the GWS CLI.

Drive Integration: Real-time listing and metadata retrieval from Google Drive.

ReAct Reasoning: Implements the "Reason + Act" pattern, allowing the agent to think, select tools, and observe results iteratively.

Streamlit UI: A clean, conversational interface for seamless human-AI interaction.

🛠️ Tech Stack
Framework: LangChain (AgentExecutor, ReAct)

LLM: Ollama (Qwen 2.5 Coder 14B)

Frontend: Streamlit

CLI Integration: Google Workspace (GWS) CLI

Language: Python 3.10+

🧱 Architecture
The agent operates through a multi-layered tool-calling system:

Natural Language Input: User asks to perform a task (e.g., "Send an apology email").

Reasoning Engine: The LLM determines which tool to use and parses the necessary parameters (recipient, subject, body).

Tool Execution: A Python wrapper executes sanitized shell commands via subprocess.

Feedback Loop: The CLI output is fed back to the LLM to confirm success or handle errors.

⚙️ Installation & Setup
Clone the repository:

Bash
git clone https://github.com/yourusername/gws-ai-agent.git
cd gws-ai-agent
Set up a Virtual Environment:

Bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
Install Dependencies:

Bash
pip install -r requirements.txt
Configure GWS CLI:
Ensure you have the GWS CLI installed and authenticated:

Bash
gws auth login
Run the Application:

Bash
streamlit run app.py


## 🏗️ DevOps & Quality Assurance
- **Containerization**: The project is fully Dockerized for consistent deployment.
- **Modern Packaging**: Uses `pyproject.toml` for dependency management.
- **Unit Testing**: Automated tests implemented with `pytest` to ensure tool reliability and robust regex parsing.

To run tests:
```bash
pytest tests/