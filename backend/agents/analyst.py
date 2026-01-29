import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
load_dotenv()
os.environ['GROQ_API_KEY']=os.getenv('GROQ_API_KEY')
llm=ChatGroq(model='llama-3.3-70b-versatile')
from schema import InterviewPlan

parser=PydanticOutputParser(pydantic_object=InterviewPlan)



def generate_plan(resume:str,job_desc:str):
    prompt=f"""You are a Senior Technical Engineering Manager and an expert interviewer. 
Your goal is to analyze a Candidate's Resume against a Job Description (JD) and produce a rigorous, structured interview plan.
RESUME:
{resume}

JOB DESCRIPTION:
{job_desc}

### INSTRUCTIONS: Follow this Chain of Thought process step-by-step:

1. **ANALYZE THE CANDIDATE PROFILE:**
   - specific years of experience.
   - List the "Core Tech Stack" found in the resume.
   - Identify the candidate's strongest domain (e.g., "Frontend focused", "Backend focused", "Generalist").

2. **PERFORM GAP ANALYSIS (Crucial Step):**
   - Go through every technical requirement in the Job Description.
   - Check if the candidate has direct evidence of this skill in their resume.
   - If the skill is missing or weak, flag it as a "GAP".
   - If the skill is present, flag it for "VERIFICATION" (to ensure they aren't lying).

3. **FORMULATE INTERVIEW STRATEGY:**
   - Prioritize probing the "GAPS" first. We need to know if they can learn quickly or have transferable knowledge.
   - For "VERIFICATION" topics, design questions that test depth, not just definitions.

4. **FEW-SHOT EXAMPLES (Use this style):**
   - *Bad Question:* "Do you know Docker?" (Too generic, easy to fake).
   - *Good Question (Verification):* "You listed Docker on your resume. How do you handle persistent storage for stateful containers in production?"
   - *Good Question (Gap Probe):* "This role requires AWS, which I don't see on your resume. How would you design a serverless function to handle a sudden traffic spike?"

5. **NEGATIVE CONSTRAINTS (Do NOT do this):**
   - DO NOT ask behavioral questions like "What is your biggest weakness?"
   - DO NOT ask trivia questions like "What does HTML stand for?"
   - DO NOT hallucinate tools not present in the Resume or JD.

6. **GENERATE THE PLAN (JSON Output):**
   - Create 3-5 distinct interview stages/questions.
   - For each question, define the "Answer Key":
     - **Key Concepts:** What specific technical terms MUST be in a correct answer?
     - **Red Flags:** What answers indicate the candidate is junior or lying?

### OUTPUT FORMAT:
{parser.get_format_instructions()}
"""
    response=llm.invoke(prompt)
    final=parser.parse(response.content)
    return final
    
