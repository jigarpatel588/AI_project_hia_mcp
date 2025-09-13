# 🚀 How to Run the HIA Project with MCP Architecture

This guide will walk you through running the Health Insights Agent (HIA) project with the new Model Context Protocol (MCP) architecture.

## 📋 Prerequisites

1. **Python 3.8+** installed
2. **Required API Keys** configured in `.streamlit/secrets.toml`:
   - Supabase URL and Key
   - Groq API Key

## 🔧 Step-by-Step Instructions

### Step 1: Install Dependencies

```bash
# Navigate to project directory
cd "D:\GCP practice\agent\hia"

# Install all required packages
python -m pip install -r requirements.txt
```

### Step 2: Verify Configuration

Check that your `.streamlit/secrets.toml` file contains:

```toml
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-key"
GROQ_API_KEY = "your-groq-api-key"
```

### Step 3: Run the Application

#### Option A: Run with MCP Server (Full MCP Architecture)

1. **Start MCP Server** (in one terminal):
   ```bash
   python start_mcp_server.py
   ```

2. **Start Streamlit App** (in another terminal):
   ```bash
   streamlit run src\main.py
   ```

#### Option B: Run with Simplified MCP Agent (Recommended for Testing)

1. **Start Streamlit App directly**:
   ```bash
   streamlit run src\main.py
   ```

   The app will automatically use the simplified MCP agent that doesn't require a separate MCP server.

### Step 4: Access the Application

1. Open your web browser
2. Navigate to: `http://localhost:8501`
3. You should see the HIA login page

### Step 5: Test the Application

1. **Login/Signup**: Use the authentication system
2. **Create Analysis Session**: Click "Create New Analysis Session"
3. **Upload PDF or Use Sample**: Choose your report source
4. **Fill Patient Details**: Enter patient information
5. **Analyze Report**: Click "Analyze Report" to test the MCP integration

## 🧪 Testing MCP Integration

### Test the Simplified MCP Agent

```bash
python test_simple_agent.py
```

This will test:
- ✅ Agent initialization
- ✅ Rate limiting
- ✅ Health knowledge access
- ✅ Analysis history
- ✅ Knowledge base updates
- ✅ PDF processing

### Test the Full MCP Architecture

```bash
python test_mcp_integration.py
```

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors**
   - Make sure you're in the correct directory
   - Check that all dependencies are installed
   - Verify Python path includes the `src` directory

2. **MCP Server Not Starting**
   - Check if MCP dependencies are properly installed
   - Verify the server command in `mcp_config.json`

3. **Streamlit App Not Loading**
   - Check if port 8501 is available
   - Try running on a different port: `streamlit run src\main.py --server.port 8502`
   - Check for any error messages in the terminal

4. **Authentication Issues**
   - Verify Supabase credentials in `.streamlit/secrets.toml`
   - Check Supabase database connection

5. **AI Analysis Not Working**
   - Verify Groq API key is valid
   - Check rate limits and API quotas
   - Ensure internet connection is stable

### Debug Mode

Enable debug logging by setting environment variables:

```bash
# Windows PowerShell
$env:MCP_LOG_LEVEL="DEBUG"
$env:STREAMLIT_LOGGER_LEVEL="debug"

# Then run the app
streamlit run src\main.py
```

## 📊 Project Structure

```
hia/
├── src/
│   ├── main.py                    # Main Streamlit app
│   ├── mcp/
│   │   ├── simple_agent.py       # Simplified MCP agent (recommended)
│   │   ├── server.py             # Full MCP server
│   │   ├── client.py             # MCP client
│   │   ├── tools.py              # MCP tools
│   │   ├── resources.py          # MCP resources
│   │   └── config.py             # MCP configuration
│   ├── agents/
│   │   └── model_manager.py      # AI model management
│   ├── components/               # UI components
│   ├── auth/                     # Authentication
│   ├── config/                   # App configuration
│   └── utils/                    # Utility functions
├── requirements.txt              # Dependencies
├── start_mcp_server.py          # MCP server startup
├── mcp_config.json              # MCP configuration
└── test_simple_agent.py         # Test script
```

## 🎯 Features Available

### With Simplified MCP Agent:
- ✅ Health report analysis using AI models
- ✅ PDF text extraction and processing
- ✅ Knowledge base management
- ✅ Rate limiting and session management
- ✅ In-context learning from previous analyses
- ✅ User authentication and session tracking

### With Full MCP Server:
- ✅ All simplified features plus:
- ✅ Distributed tool architecture
- ✅ Resource sharing across applications
- ✅ Standardized MCP protocol communication
- ✅ Enhanced scalability and modularity

## 🚀 Next Steps

1. **Test the Application**: Run through the complete workflow
2. **Customize Configuration**: Modify settings in `src/mcp/config.py`
3. **Add New Tools**: Extend the MCP tools in `src/mcp/tools.py`
4. **Add New Resources**: Extend MCP resources in `src/mcp/resources.py`
5. **Deploy**: Follow deployment guidelines for your platform

## 📚 Documentation

- **MCP Architecture**: See `MCP_ARCHITECTURE.md` for detailed technical documentation
- **API Reference**: Check individual module docstrings
- **Configuration**: See `src/mcp/config.py` for all available options

## 🆘 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review error messages in the terminal
3. Verify all dependencies are installed
4. Check the configuration files
5. Test with the simplified agent first

---

**Happy Analyzing! 🩺✨**
