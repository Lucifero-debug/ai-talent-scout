import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
load_dotenv()
os.environ['GROQ_API_KEY']=os.getenv('GROQ_API_KEY')
llm=ChatGroq(model='llama-3.3-70b-versatile')
from schema import InterviewResult

parser=PydanticOutputParser(pydantic_object=InterviewResult)


def evaluate_interview(message:str,plan:dict):
    rubrics = ""
    for stage in plan.get("interview_stages", []):
        rubrics += f"- {stage['topic']}: Expecting {stage['key_concepts_to_listen_for']}\n"
    prompt=f"""You are a Senior Bar Raiser at a top tech company.
    Your task is to evaluate a technical interview transcript.

    ### INPUTS:
    1. **Rubrics:** What the candidate WAS SUPPOSED to know.
    2. **Transcript:** What the candidate ACTUALLY said.

    Transcript:{message}
    Rubrics:{rubrics}

    ### GRADING CRITERIA:
    - **0-3 (Fail):** Completely missed the concept or gave wrong answers.
    - **4-6 (Weak):** Vague, high-level answers without technical depth.
    - **7-8 (Pass):** Correct concepts, good examples.
    - **9-10 (Strong):** Deep understanding, mentioned trade-offs or edge cases.

    ### OUTPUT:
    Generate a structured JSON report.
    - Be strict. Do not give 10/10 unless the answer was perfect.
    - For 'hiring_recommendation', be decisive.
    {parser.get_format_instructions()}
    """
    response=llm.invoke(prompt)
    final=parser.parse(response.content)
    print(final)
