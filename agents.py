from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
load_dotenv()

# model setup
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0,timeout=30,max_retries=2,)

# 1st agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )

# 2nd agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )

# writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed, long-form research report on the topic below.
Topic: {topic}
Research Gathered:
{research}
Structure the report as:
- Introduction (at least 150 words, framing why this topic matters)
- Key Findings (minimum 3 points, each explained in at least 200-300 words with specific facts, figures, names, dates, or examples drawn directly from the research gathered — do not write generic or vague statements)
- Conclusion (at least 150 words, synthesizing the findings and their implications)
- Sources (list all URLs found in the research)
Be detailed, factual and professional. Aim for a comprehensive report, not a brief summary. Prioritize specific, concrete details over general statements."""),
])
writer_chain = writer_prompt | llm | StrOutputParser()

# critic_chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.
Report:
{report}
Respond in this exact format:
Score: X/10
Strengths:
- ...
- ...
Areas to Improve:
- ...
- ...
One line verdict:
..."""),
])
critic_chain = critic_prompt | llm | StrOutputParser()