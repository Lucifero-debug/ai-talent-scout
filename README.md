# 🎯 AI Talent Scout

An intelligent AI-powered interview assistant that conducts personalized technical interviews based on job descriptions and resumes. Built with LangChain, LangGraph, and FastAPI for the backend, and Next.js for a modern frontend interface.

## ✨ Features

- **Intelligent Interview Planning**: Automatically generates customized interview questions based on resume and job description analysis
- **Multi-Agent System**: Uses LangGraph to orchestrate multiple AI agents (Analyst, Interviewer, Evaluator)
- **Real-time Conversational Interface**: Interactive chat-based interview experience
- **Session Management**: Maintains conversation context across multiple interactions
- **Modern UI**: Clean, responsive Next.js frontend with Tailwind CSS
- **RESTful API**: FastAPI backend for seamless communication

## 🏗️ Architecture

```
ai-talent-scout/
├── backend/
│   ├── agents/
│   │   ├── analyst.py        # Analyzes resume & job description
│   │   ├── interviewer.py    # Conducts the interview
│   │   └── evaluater.py      # Evaluates responses
│   ├── main.py               # FastAPI application
│   ├── schema.py             # Data models
│   └── .env                  # Environment variables
├── frontend/
│   ├── app/                  # Next.js app directory
│   ├── public/               # Static assets
│   └── package.json          # Frontend dependencies
└── requirements.txt          # Python dependencies
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Navigate to the project root:
```bash
cd ai-talent-scout
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file in the `backend/` directory with your API keys:
```env
GROQ_API_KEY=your_groq_api_key_here
```

5. Place your files:
- Put your resume as `main-resume.docx` in the `backend/` directory
- Put your job description as `job_desc.txt` in the `backend/` directory

6. Run the backend server:
```bash
cd backend
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📚 Tech Stack

### Backend
- **FastAPI**: Modern web framework for building APIs
- **LangChain**: Framework for developing LLM applications
- **LangGraph**: Library for building stateful, multi-agent applications
- **LangChain-Groq**: Integration with Groq's fast LLM inference
- **Pydantic**: Data validation using Python type annotations
- **python-docx**: Working with Word documents
- **PyPDF2**: PDF processing capabilities

### Frontend
- **Next.js 16**: React framework for production
- **React 19**: UI library
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client for API requests
- **Lucide React**: Beautiful icon library

## 🔌 API Endpoints

### `GET /`
Health check endpoint
```json
{
  "status": "TalentScout AI is Ready 🚀"
}
```

### `POST /start`
Start a new interview session
**Response:**
```json
{
  "session_id": "abc12345",
  "message": "Hello! I'm your AI interviewer..."
}
```

### `POST /chat`
Continue the interview conversation
**Request:**
```json
{
  "session_id": "abc12345",
  "user_text": "Your answer here"
}
```
**Response:**
```json
{
  "message": "AI interviewer's next question or feedback"
}
```

## 🤖 How It Works

1. **Analysis Phase**: The Analyst agent reviews your resume and job description to create a tailored interview plan
2. **Interview Phase**: The Interviewer agent conducts the interview based on the generated plan, asking relevant questions
3. **Evaluation Phase**: The Evaluator agent assesses responses and provides feedback
4. **State Management**: LangGraph maintains conversation state and orchestrates agent transitions

## 🛠️ Development

### Running Tests
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Building for Production

**Backend:**
```bash
# The FastAPI app can be deployed with:
uvicorn main:app --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm run build
npm start
```

## 📝 Configuration

You can customize the interview behavior by modifying:
- `backend/agents/analyst.py`: Interview plan generation logic
- `backend/agents/interviewer.py`: Question flow and conversation handling
- `backend/agents/evaluater.py`: Response evaluation criteria

## 🔒 Environment Variables

Required environment variables in `backend/.env`:
```env
GROQ_API_KEY=your_api_key
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built with [LangChain](https://langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/)
- Powered by [Groq](https://groq.com/) for fast LLM inference
- UI components styled with [Tailwind CSS](https://tailwindcss.com/)

---

Made with ❤️ for better interview experiences