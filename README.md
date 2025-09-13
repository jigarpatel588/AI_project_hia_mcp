# 🩺 HIA (Health Insights Agent)

AI Agent to analyze blood reports and provide detailed health insights.

<p align="center">
  <a href="https://github.com/harshhh28/hia/issues"><img src="https://img.shields.io/github/issues/harshhh28/hia"></a> 
  <a href="https://github.com/harshhh28/hia/stargazers"><img src="https://img.shields.io/github/stars/harshhh28/hia"></a>
  <a href="https://github.com/harshhh28/hia/network/members"><img src="https://img.shields.io/github/forks/harshhh28/hia"></a>
  <a href="https://github.com/harshhh28/hia/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-blue.svg">
  </a>
</p>

<p align="center">
  <a href="#-features">Features</a> |
  <a href="#%EF%B8%8F-tech-stack">Tech Stack</a> |
  <a href="#-installation">Installation</a> |
  <a href="#-contributing">Contributing</a> |
  <a href="#%EF%B8%8F-author">Author</a>
</p>

<p align="center">
  <a href="https://github.com/harshhh28/hia"><img src="https://raw.githubusercontent.com/harshhh28/hia/main/public/HIA_demo.gif" alt="Usage Demo"></a>
</p>

## 🌟 Features

- **MCP Architecture**: Model Context Protocol for modular AI tool communication
- Intelligent agent-based architecture with multi-model cascade system
- In-context learning from previous analyses and knowledge base building
- Medical report analysis with personalized health insights
- PDF upload, validation and text extraction (up to 20MB)
- Secure user authentication and session management
- Session history with report analysis tracking
- Modern, responsive UI with real-time feedback
- Extensible tool and resource system via MCP

## 🛠️ Tech Stack

- **Frontend Framework**: Streamlit
- **AI Integration**: Multi-model architecture via Groq
  - Primary: meta-llama/llama-4-maverick-17b-128e-instruct
  - Secondary: llama-3.3-70b-versatile
  - Tertiary: llama-3.1-8b-instant
  - Fallback: llama3-70b-8192
- **Database**: Supabase
- **PDF Processing**: PDFPlumber
- **Authentication**: Supabase Auth
- **Architecture**: Model Context Protocol (MCP) for modular AI tool communication

## 🚀 Installation

#### Requirements 📋

- Python 3.8+
- Streamlit 1.30.0+
- Supabase account
- Groq API key
- PDFPlumber
- Python-magic-bin (Windows) or Python-magic (Linux/Mac)

#### Getting Started 📝

1. Clone the repository:

```bash
git clone https://github.com/harshhh28/hia.git
cd hia
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Required environment variables (in `.streamlit/secrets.toml`):

```toml
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-key"
GROQ_API_KEY = "your-groq-api-key"
```

4. Set up Supabase database schema:

The application requires the following tables in your Supabase database:

![database schema](https://raw.githubusercontent.com/harshhh28/hia/main/public/db/schema.png)

You can use the SQL script provided at `public/db/script.sql` <a href="https://www.github.com/harshhh28/hia/blob/main/public/db/script.sql">[link]</a> to set up the required database schema.

(PS: You can turn off the email confimation on signup in Supabase settings -> signup -> email)

5. Run the application:

```bash
streamlit run src\main.py
```

## 🔧 MCP Architecture

HIA now uses the Model Context Protocol (MCP) for modular AI tool communication. This provides better scalability, maintainability, and extensibility.

### MCP Server

Start the MCP server separately:

```bash
python start_mcp_server.py
```

### MCP Configuration

The MCP server can be configured using environment variables or the `mcp_config.json` file:

```json
{
  "mcpServers": {
    "hia-health-agent": {
      "command": "python",
      "args": ["start_mcp_server.py"],
      "env": {
        "PYTHONPATH": "src"
      }
    }
  }
}
```

### Available MCP Tools

- **health_analysis**: Analyzes health reports using AI models
- **pdf_processor**: Extracts text and validates PDF files
- **knowledge_base**: Manages health knowledge and learning patterns

### Available MCP Resources

- **health_knowledge**: Comprehensive medical knowledge base
- **analysis_history**: Historical analysis data and patterns

For detailed MCP architecture information, see [MCP_ARCHITECTURE.md](MCP_ARCHITECTURE.md).

## 📁 Project Structure

```
hia/
├── requirements.txt
├── README.md
├── MCP_ARCHITECTURE.md        # MCP architecture documentation
├── mcp_config.json           # MCP server configuration
├── start_mcp_server.py       # MCP server startup script
├── src/
│   ├── main.py               # Application entry point
│   ├── auth/                 # Authentication related modules
│   │   ├── auth_service.py   # Supabase auth integration
│   │   └── session_manager.py # Session management
│   ├── components/           # UI Components
│   │   ├── analysis_form.py  # Report analysis form
│   │   ├── auth_pages.py     # Login/Signup pages
│   │   ├── footer.py        # Footer component
│   │   └── sidebar.py       # Sidebar navigation
│   ├── config/              # Configuration files
│   │   ├── app_config.py    # App settings
│   │   └── prompts.py       # AI prompts
│   ├── services/            # Service integrations
│   │   └── ai_service.py    # AI service integration (legacy)
│   ├── agents/              # Agent-based architecture components
│   │   ├── analysis_agent.py # Legacy analysis agent
│   │   ├── mcp_analysis_agent.py # MCP-based analysis agent
│   │   └── model_manager.py  # Model management
│   ├── mcp/                 # Model Context Protocol implementation
│   │   ├── __init__.py      # MCP module initialization
│   │   ├── server.py        # MCP server implementation
│   │   ├── client.py        # MCP client implementation
│   │   ├── tools.py         # MCP tools (health analysis, PDF processing, etc.)
│   │   ├── resources.py     # MCP resources (knowledge base, history)
│   │   └── config.py        # MCP configuration
│   └── utils/               # Utility functions
│       ├── validators.py    # Input validation
│       └── pdf_extractor.py # PDF processing
```

