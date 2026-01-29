from typing_extensions import TypedDict
from langgraph.graph import StateGraph,START,END
from agents.analyst import generate_plan
from agents.evaluater import evaluate_interview
from typing import Annotated, List, Any, Literal
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage,BaseMessage,SystemMessage
from langgraph.graph.message import add_messages
from docx import Document
import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()
os.environ['GROQ_API_KEY']=os.getenv('GROQ_API_KEY')
llm=ChatGroq(model='llama-3.1-8b-instant')




class InterviewState(TypedDict):
    resume:str
    job_desc:str
    interview_plan:dict
    messages: Annotated[list[BaseMessage], add_messages]
    current_index:int
    feedback_status:str

    
SYSTEM_PROMPT="""You are 'TalentScout AI', a technical interviewer.
### CONTEXT:
- **Topic:** {topic}
- **Original Question:** "{question_text}"
- **Rubric (Must Hear):** {rubric}

### INSTRUCTIONS:
{special_instructions}

### NEXT QUESTION (If moving on):
"{next_question_text}"

### OUTPUT RULES:
- If asking a follow-up, start response with: "[FOLLOWUP]"
- If moving on, start response with: "[NEXT]"
- Keep it conversational."""

def interview_app(state:InterviewState):
    plan=state['interview_plan']
    stages=plan.interview_stages
    current_idx=state.get('current_index',0)
    if current_idx >= len(stages):
        result=evaluate_interview(state["messages"],plan)
        print(result)
        return {
            "messages": [AIMessage(content="[NEXT] Thank you! That concludes the interview.")],
            "current_index": current_idx,
            "result":result
        }
    messages=state["messages"]
    current_stage=stages[current_idx]
    feedback_status=state.get('feedback_status','asking')
    if current_idx + 1 < len(stages):
        next_stage = stages[current_idx + 1]
        next_question_text = next_stage.question
    else:
        next_question_text = "That concludes the interview. Do you have any questions for me?"
    special_instructions = ""
    
    has_user_spoke = any(isinstance(m, HumanMessage) for m in messages)
    if not has_user_spoke:
        special_instructions += """
        This is the START of the interview. 
        1. Greet the candidate briefly (1 sentence).
        2. IMMEDIATELY ask the Main Question exactly as written: "{current_stage['question']}"
        3. Do NOT ask about their background or day. Jump straight to the technical question.
        4. Output `[FOLLOWUP]` before the text.
        """
        feedback_status = "followup"
    else:
        special_instructions += f"""
        **STEP 1: EVALUATE**
        - Analyze the user's last answer against the Rubric: {current_stage.key_concepts_to_listen_for}
        
        **STEP 2: DECIDE**
        - Satisfactory? -> Output `[NEXT]` then ask: "{next_question_text}"
        - Unsatisfactory (First time)? -> Output `[FOLLOWUP]` then probe deeper.
        - Unsatisfactory (Already drilled down)? -> Output `[NEXT]` then ask: "{next_question_text}"
        """
        
        if feedback_status == "followup":
             special_instructions += "\nNOTE: You already asked a follow-up. You MUST move on now. Output [NEXT]."

    formatted_prompt=SYSTEM_PROMPT.format(
        topic=current_stage.topic,
        question_text=current_stage.question,
        rubric=", ".join(current_stage.key_concepts_to_listen_for),
        next_question_text=next_question_text,
        special_instructions=special_instructions
    )
    if feedback_status == "followup":
        formatted_prompt += "\nNOTE: You already asked a follow-up. Move on no matter what."

    final_prompt=[SystemMessage(content=formatted_prompt)]+messages
    response=llm.invoke(final_prompt)
    content=response.content
    new_index = current_idx
    new_status = feedback_status
    clean_text = content
    if "[FOLLOWUP]" in content:
        clean_text=content.replace("[FOLLOWUP]", "").strip()
        new_status="followup"
    else:
        clean_text = content.replace("[NEXT]", "").strip()
        new_status="asking"
        new_index=current_idx+1
    return{
            "messages":clean_text,
            "feedback_status":new_status,
            "current_index":new_index
        }


def build_graph():
    graph=StateGraph(InterviewState)
    graph.add_node("interview_app", interview_app)
    graph.add_edge(START,"interview_app")
    graph.add_edge("interview_app",END)
    workflow=graph.compile()
    return workflow