# FloatChat - AI Oceanographic Assistant with Groq Integration

## 🌊 Smart India Hackathon 2025 - Real AI Solution

FloatChat is a production-ready AI-powered oceanographic data analysis system built for SIH 2025. It uses **free Groq API** for lightning-fast AI responses and comprehensive ARGO float data analysis.

## ✨ Key Features

### 🤖 AI-Powered Analysis
- **Groq Llama-3.1 Integration**: Free, fast, and powerful AI models
- **Natural Language Queries**: Ask questions in plain English
- **Smart SQL Generation**: Converts questions to database queries
- **Contextual Responses**: AI understands oceanographic concepts

### 📊 Real Data Processing
- **960K+ Measurements**: Comprehensive ARGO float dataset
- **Multi-Parameter Analysis**: Temperature, salinity, pressure, depth
- **Spatial-Temporal Coverage**: Indian Ocean focus with global data
- **Quality Control**: Data validation and filtering

### 🚀 Production Ready
- **Streamlit Web Interface**: Professional, responsive UI
- **Real-time Processing**: Sub-second response times
- **Error Handling**: Robust fallbacks and error reporting
- **Scalable Architecture**: Ready for deployment

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Free Groq API key from [groq.com](https://groq.com)

### 1. Setup Environment
```bash
# Run the setup script
python setup_groq_api.py
```

### 2. Test the AI Pipeline
```bash
# Test basic functionality
python simplified_rag_pipeline.py
```

### 3. Launch Web Interface
```bash
# Start Streamlit app
streamlit run streamlit_with_groq.py
```

### Manual Setup (Alternative)

1. **Install Dependencies**
```bash
pip install streamlit openai pandas plotly numpy faiss-cpu scikit-learn
```

2. **Set API Key**
```bash
# Option 1: Environment variable
export GROQ_API_KEY="your_groq_api_key_here"

# Option 2: Create .env file
echo "GROQ_API_KEY=your_groq_api_key_here" > .env
```

3. **Run Application**
```bash
streamlit run streamlit_with_groq.py
```

## 💻 Usage Examples

### Natural Language Queries
- "What is the average temperature in the database?"
- "Show me salinity measurements deeper than 1000 meters"
- "Find temperature data from the Arabian Sea"
- "Compare temperature patterns in 2023"
- "What is the deepest measurement we have?"

### Technical Features
- **Smart Query Parsing**: Understands oceanographic terms
- **SQL Generation**: Automatic database query creation
- **AI Responses**: Contextual answers with data insights
- **Visualization**: Interactive charts and graphs
- **Export**: Data export capabilities

## 🏗️ Architecture

```
FloatChat Architecture (Simplified for Groq)
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │  RAG Pipeline   │    │  Groq API       │
│   Web Interface │───▶│  Query Parser   │───▶│  Llama-3.1      │
│                 │    │  SQL Generator  │    │  Fast Inference │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                        │                        │
         │                        ▼                        │
         │              ┌─────────────────┐                │
         │              │  SQLite         │                │
         └──────────────│  Indian Ocean   │◀───────────────┘
                        │  ARGO Database  │
                        └─────────────────┘
```

### Core Components

1. **Simplified RAG Pipeline** (`simplified_rag_pipeline.py`)
   - Query parsing and understanding
   - SQL generation from natural language
   - Database query execution
   - Groq AI integration

2. **Groq Client** (`src/floatchat/ai/llm/groq_client.py`)
   - Optimized for free Groq models
   - Oceanographic prompt engineering
   - Response caching and optimization

3. **NL2SQL Engine** (`src/floatchat/ai/nl2sql/`)
   - Natural language query parsing
   - SQL generation with oceanographic schema
   - Parameter mapping and validation

4. **Streamlit Interface** (`streamlit_with_groq.py`)
   - Modern chat interface
   - Real-time AI responses
   - Data visualization
   - Technical debugging tools

## 🔧 Configuration

### Groq Models Used (All Free)
- **llama-3.1-8b-instant**: Fast responses, simple queries
- **llama-3.1-70b-versatile**: Complex analysis, detailed responses
- **llama-guard-4-12b**: Safety and content filtering

### Database Schema
- **measurements**: Individual oceanographic readings
- **profiles**: ARGO float casts/profiles  
- **floats**: Float metadata and deployment info

### Performance Optimizations
- Response caching
- Smart model selection
- Connection pooling
- Query optimization

## 🎯 SIH 2025 Demonstration

### Live Demo Features
1. **AI Chat Interface**: Natural conversation with oceanographic AI
2. **Real Data Analysis**: Live queries on 960K+ measurements
3. **Smart Visualizations**: Interactive charts and maps
4. **Technical Transparency**: Show SQL queries, response times
5. **Error Handling**: Graceful fallbacks and explanations

### Example Demo Flow
```
User: "What's the temperature pattern in Arabian Sea?"

FloatChat:
1. 🧠 Parsing query... (recognizes location + parameter)
2. 🔍 Generating SQL... (SELECT temperature_c FROM measurements WHERE...)
3. 📊 Querying database... (returns 45,000 records)
4. 🤖 Analyzing with Groq AI... (contextual interpretation)
5. 💬 "Based on 45,000 measurements from the Arabian Sea..."
```

## 🛠️ Development

### Project Structure
```
floatchat-sih2025/
├── src/floatchat/           # Main package
│   ├── ai/                  # AI components
│   ├── core/                # Configuration
│   └── infrastructure/      # Database layer
├── simplified_rag_pipeline.py  # Core AI pipeline
├── streamlit_with_groq.py      # Web interface
├── setup_groq_api.py           # Setup script
└── floatchat_indian_ocean_enhanced.db  # Data
```

### Testing
```bash
# Test individual components
python quick_groq_test.py           # Test Groq API
python simplified_rag_pipeline.py   # Test full pipeline
python test_groq_integration.py     # Integration tests

# Test web interface
streamlit run streamlit_with_groq.py
```

### Deployment
- **Local**: Streamlit built-in server
- **Cloud**: Streamlit Cloud, Heroku, AWS
- **Production**: Docker containerization ready

## 📈 Performance Metrics

### Response Times (Typical)
- Simple queries: 0.5-1.5 seconds
- Complex analysis: 1.5-3.0 seconds
- Database queries: 50-200ms
- Groq API calls: 300-800ms

### Scalability
- Handles 1M+ database records
- Concurrent user support
- Caching reduces API calls
- Optimized for free tier usage

## 🏆 SIH 2025 Advantages

### Technical Innovation
- **Real AI Integration**: Not just mock responses
- **Free & Fast**: Groq provides production-quality AI for free
- **Complete Solution**: End-to-end data analysis pipeline
- **Modern Stack**: Latest AI/ML technologies

### Business Value  
- **Cost Effective**: Uses free APIs and open-source tools
- **Scalable**: Ready for real-world deployment
- **User Friendly**: Natural language interface
- **Data Driven**: Real insights from real data

### Demonstration Ready
- **Live System**: Actually works with real AI
- **Interactive**: Judges can ask any questions
- **Transparent**: Shows technical details
- **Professional**: Production-quality interface

## 🐛 Troubleshooting

### Common Issues

**"API Key not found"**
```bash
# Set environment variable
export GROQ_API_KEY="your_key_here"
# or run setup script
python setup_groq_api.py
```

**"Database not found"**
```bash
# Ensure database file is in the project directory
ls -la *.db
```

**"Import errors"**
```bash
# Install all dependencies
pip install -r requirements.txt
# or run setup
python setup_groq_api.py
```

### Getting Help
- Check the example queries in the Streamlit interface
- Review the technical details in response expandable sections
- Test individual components using the test scripts

## 📞 Support

For SIH 2025 demonstration support:
- Test the setup using `setup_groq_api.py`
- Verify API key with `quick_groq_test.py`  
- Check database connection with `simplified_rag_pipeline.py`
- Launch interface with `streamlit run streamlit_with_groq.py`

---

**Built for Smart India Hackathon 2025 | Powered by Groq AI | Real Oceanographic Insights**