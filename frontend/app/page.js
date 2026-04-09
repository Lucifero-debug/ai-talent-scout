"use client";
import { useState, useEffect, useRef } from "react";
import axios from "axios";
import { Mic, Power, Loader2, Upload, CheckCircle } from "lucide-react";
import { useSpeech } from "./hooks/useSpeech"; // Ensure path matches your project structure

export default function Home() {
  // CHANGE 1: Destructure 'toggleListening'
  const { isListening, transcript, toggleListening, speak } = useSpeech();
  
  // UI State
  const [step, setStep] = useState("setup");
  const [sessionId, setSessionId] = useState("");
  
  // Setup Form State
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDesc, setJobDesc] = useState("");
  const [isUploading, setIsUploading] = useState(false);

  // Interview State
  const [aiState, setAiState] = useState("idle");
  const [aiMessage, setAiMessage] = useState("");

  const hasSentRef = useRef(false);

  // Initialize Session ID on mount
  useEffect(() => {
    setSessionId(Math.random().toString(36).substring(7));
  }, []);

  // Auto-Send Logic
  useEffect(() => {
    // We trigger send only if listening has stopped AND we have text
    if (!isListening && transcript.length > 2 && !hasSentRef.current && step === "interview") {
      print(transcript)
      handleChat(transcript);
      hasSentRef.current = true;
    }
    if (isListening) {
      setAiState("listening");
      hasSentRef.current = false;
    }
  }, [isListening, transcript, step]);

  // --- API HANDLERS ---

  const handleStartInterview = async (e) => {
    e.preventDefault();
    if (!resumeFile || !jobDesc) return alert("Please upload a resume and job description.");

    setIsUploading(true);
    
    // CHANGE 2: Fix FormData sending (It was commented out in your snippet)
    const formData = new FormData();
    formData.append("resume", resumeFile);
    formData.append("job_desc", jobDesc);
    formData.append("session_id", sessionId);

    try {
      // Send FormData with correct headers
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const res = await axios.post(`${apiUrl}/start`, formData, {
  headers: {
    "Content-Type": "multipart/form-data",
  },
});
      
      setAiMessage(res.data.message);
      speak(res.data.message);
 const serverSessionId = res.data.session_id;
      
      setSessionId(serverSessionId)
      
      setStep("interview");
      setAiState("speaking");
      setTimeout(() => setAiState("idle"), 4000);
      
    } catch (error) {
      console.error(error);
      alert("Failed to start session. Check console.");
    } finally {
      setIsUploading(false);
    }
  };

  const handleChat = async (userText) => {
    setAiState("thinking");
    console.log(sessionId)
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await axios.post(`${apiUrl}/chat`, {
        session_id: sessionId,
        user_text: userText
      });
      console.log("response",res)
      const aiResponse = res.data.message;
      setAiMessage(aiResponse);
      speak(aiResponse);
      setAiState("speaking");
      // Rough estimate for speech duration: 50ms per character
      setTimeout(() => setAiState("idle"), aiResponse.length * 50);
    } catch (error) {
      console.error(error);
      setAiMessage("Connection Error.");
      setAiState("idle");
    }
  };

  // --- RENDER ---

  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-slate-950 text-white p-6 relative overflow-hidden font-sans">
      
      {/* Background Gradients */}
      <div className="absolute top-0 left-0 w-96 h-96 bg-blue-600/20 rounded-full blur-[100px] -translate-x-1/2 -translate-y-1/2"></div>
      <div className="absolute bottom-0 right-0 w-96 h-96 bg-purple-600/20 rounded-full blur-[100px] translate-x-1/2 translate-y-1/2"></div>

      {/* Header */}
      <div className="z-10 text-center mb-8">
        <h1 className="text-4xl font-bold tracking-tight bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent mb-2">
          TalentScout AI
        </h1>
      </div>

      {/* --- STEP 1: SETUP FORM --- */}
      {step === "setup" && (
        <div className="z-10 w-full max-w-md bg-slate-900/50 backdrop-blur-md p-8 rounded-2xl border border-slate-800 shadow-xl transition-all duration-500">
          <h2 className="text-xl font-semibold mb-6 text-slate-200">Interview Setup</h2>
          
          <form onSubmit={handleStartInterview} className="space-y-6">
            
            {/* Resume Upload */}
            <div className="space-y-2">
              <label className="text-sm text-slate-400 font-medium">Upload Resume (PDF/TXT)</label>
              <div className={`relative border-2 border-dashed rounded-xl p-6 text-center transition-colors ${resumeFile ? "border-green-500/50 bg-green-500/10" : "border-slate-700 hover:border-slate-500 hover:bg-slate-800/50"}`}>
                <input 
                  type="file" 
                  accept=".pdf,.txt,.doc,.docx"
                  onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                <div className="flex flex-col items-center gap-2">
                  {resumeFile ? (
                    <>
                      <CheckCircle className="text-green-400 w-8 h-8" />
                      <span className="text-sm text-green-300 font-medium truncate max-w-[200px]">{resumeFile.name}</span>
                    </>
                  ) : (
                    <>
                      <Upload className="text-slate-500 w-8 h-8" />
                      <span className="text-sm text-slate-500">Click to upload</span>
                    </>
                  )}
                </div>
              </div>
            </div>

            {/* Job Description */}
            <div className="space-y-2">
              <label className="text-sm text-slate-400 font-medium">Job Description</label>
              <textarea 
                value={jobDesc}
                onChange={(e) => setJobDesc(e.target.value)}
                placeholder="Paste the Job Description here..."
                className="w-full h-32 bg-slate-800/50 border border-slate-700 rounded-xl p-4 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none resize-none placeholder-slate-600"
              />
            </div>

            <button 
              type="submit"
              disabled={!resumeFile || !jobDesc || isUploading}
              className="w-full bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 disabled:cursor-not-allowed text-white font-bold py-4 rounded-xl flex items-center justify-center gap-2 transition-all"
            >
              {isUploading ? <Loader2 className="animate-spin" /> : <Power size={20} />}
              {isUploading ? "Analyzing Profile..." : "Start Interview"}
            </button>
          </form>
        </div>
      )}

      {/* --- STEP 2: INTERVIEW MODE --- */}
      {step === "interview" && (
        <div className="flex flex-col items-center w-full max-w-2xl animate-in fade-in duration-700">
          
          {/* Visualizer */}
          <div className="relative mb-12 group">
            <div className={`absolute inset-0 rounded-full blur-2xl transition-all duration-500 
              ${aiState === "listening" ? "bg-red-500/30 scale-125" : 
                aiState === "thinking" ? "bg-blue-500/30 scale-110 animate-pulse" : 
                aiState === "speaking" ? "bg-purple-500/30 scale-125" : "bg-transparent"}`} 
            />
            
            <button 
              // CHANGE 3: Use toggleListening (Click to Start / Click again to Stop)
              onClick={toggleListening}
              // Only disable if AI is thinking or speaking. Enabled during 'listening' so you can stop.
              disabled={aiState === "thinking" || aiState === "speaking"}
              className={`relative z-10 w-48 h-48 rounded-full flex items-center justify-center border-4 bg-slate-900 shadow-2xl transition-all duration-300
                ${aiState === "listening" ? "border-red-500 scale-110 cursor-pointer" : 
                  aiState === "thinking" ? "border-blue-500 cursor-wait" : 
                  aiState === "speaking" ? "border-purple-500 cursor-wait" : "border-slate-700 hover:border-slate-500"}`}
            >
              {aiState === "thinking" ? (
                <Loader2 size={64} className="animate-spin text-blue-400" />
              ) : (
                // CHANGE 4: Show Stop Icon (Red Square) if listening, else Mic
                aiState === "listening" ? (
                  <div className="w-16 h-16 bg-red-500 rounded-xl animate-pulse shadow-[0_0_15px_rgba(239,68,68,0.5)]" />
                ) : (
                  <Mic size={56} className="text-slate-400" />
                )
              )}
            </button>
          </div>

          {/* Transcript Area */}
          <div className="w-full space-y-6 text-center">
            <div className="h-8">
              <p className={`text-slate-400 italic transition-opacity duration-300 ${transcript ? "opacity-100" : "opacity-0"}`}>
              {transcript}
              </p>
            </div>

            <div className="bg-slate-900/60 border border-slate-800 p-8 rounded-3xl backdrop-blur-xl shadow-2xl min-h-[160px] flex items-center justify-center">
              <p className="text-xl font-light text-slate-100 leading-relaxed max-w-lg">
                {aiMessage}
              </p>
            </div>
            
            <p className="text-xs text-slate-500 uppercase tracking-widest mt-8">
              {aiState === "listening" ? "Listening... (Tap to Stop)" : aiState === "speaking" ? "AI Speaking..." : "Tap Mic to Reply"}
            </p>
          </div>
        </div>
      )}

    </main>
  );
}