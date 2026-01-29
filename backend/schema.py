from pydantic import BaseModel, Field
from typing import List

class QuestionGuide(BaseModel):
    topic: str = Field(description="The technical topic, e.g., 'React Hooks'")
    question: str = Field(description="The actual question to ask the candidate")
    
    difficulty: str = Field(description="Easy, Medium, or Hard")
    
    key_concepts_to_listen_for: List[str] = Field(
        description="List of 3-5 keywords or concepts the candidate MUST mention in a good answer."
    )
    
    red_flags: List[str] = Field(
        description="Specific wrong answers or misconceptions to watch out for."
    )

class InterviewPlan(BaseModel):
    candidate_name: str
    years_of_experience: float
    summary_of_gaps: str = Field(description="One sentence summary of what the candidate is missing.")
    
    interview_stages: List[QuestionGuide] = Field(
        description="Ordered list of 3-5 questions with grading guides."
    )

class TopicScore(BaseModel):
    topic: str
    score: int = Field(description="Score out of 10")
    feedback: str = Field(description="Specific feedback on this topic")
    status: str = Field(description="'Pass' or 'Fail' for this specific topic")

class InterviewResult(BaseModel):
    candidate_name: str
    total_score: float = Field(description="Average score out of 10")
    topic_scores: List[TopicScore]
    summary: str = Field(description="Executive summary of the candidate's performance")
    hiring_recommendation: str = Field(description="'Strong Hire', 'Hire', 'Weak Hire', or 'No Hire'")