from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from agents.interviewer import build_graph
from agents.analyst import generate_plan
from docx import Document
import uuid

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ai-talent-scout-navy.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Memory (For testing purposes)
SESSIONS = {}

# --- Helper to Load Files Once ---
def load_local_files():
    try:
        doc = Document("main-resume.docx")
        resume_text = "\n".join([para.text for para in doc.paragraphs])
        with open('job_desc.txt', 'r', encoding='utf-8') as f:
            jd_text = f.read()
        return resume_text, jd_text
    except Exception as e:
        raise RuntimeError(f"Error loading files: {e}")

# --- Data Models ---
class ChatRequest(BaseModel):
    session_id: str
    user_text: str

# --- Endpoints ---

@app.get("/")
def home():
    return {"status": "TalentScout AI is Ready 🚀"}

@app.post("/start")
async def start_interview():
    # 1. Load Data
    try:
        resume_text, jd_text = load_local_files()
        print("📄 Files Loaded.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 2. Generate Plan (The "Brain") 
    print("🧠 Generating Plan...")
    plan = generate_plan(resume=resume_text, job_desc=jd_text)
    
    # 3. Initialize State
    initial_state = {
        "messages": [], 
        "interview_plan": plan,
        "current_index": 0,
        "feedback_status": "asking",
        "resume": resume_text,
        "job_desc": jd_text
    }

    # 4. Compile Graph & Run First Turn
    graph_app = build_graph()
    result = graph_app.invoke(initial_state)
    
    # 5. Save Session
    session_id = str(uuid.uuid4())[:8]
    SESSIONS[session_id] = result # Save the updated state
    print(f"session:{session_id}")
    
    ai_msg = result["messages"][-1]
    
    return {
        "session_id": session_id,
        "message": ai_msg.content
    }

@app.post("/chat")
async def chat(req: ChatRequest):
    # 1. Retrieve Session
    if req.session_id not in SESSIONS:
        raise HTTPException(status_code=404, detail="Session not found")
    
    current_state = SESSIONS[req.session_id]
    print(f"Chat:{req}")
    

    current_state["messages"].append(HumanMessage(content=req.user_text))
    
    # 3. Run Graph
    graph_app = build_graph()
    result = graph_app.invoke(current_state)
    
    # 4. Update Session & Return
    SESSIONS[req.session_id] = result
    ai_msg = result["messages"][-1]
    print(f"Final message:{result["messages"]}")
    
    return {
        "message": ai_msg.content
    }
