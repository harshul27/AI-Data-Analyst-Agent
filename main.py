# main.py
from dotenv import load_dotenv; load_dotenv()
import os, time, json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.messages import HumanMessage, AIMessage
from tools import tools, load_dataset, set_data, auto_convert_types
import pandas as pd
from schema import AnalysisOutput, SYSTEM_PROMPT

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise RuntimeError("GOOGLE_API_KEY is not set in .env")

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1, api_key=api_key)
parser = PydanticOutputParser(pydantic_object=AnalysisOutput)

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    MessagesPlaceholder("chat_history"),
    ("human","{query}"),
    MessagesPlaceholder("agent_scratchpad"),
]).partial(format_instructions=parser.get_format_instructions())

agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

chat_history=[]
print(" AI Data Analyst (type 'exit' to quit)")

# Load default dataset
default_path = "data/raw_sales.csv"
if os.path.exists(default_path):
    try:
        df = pd.read_csv(default_path, low_memory=False)
        df = auto_convert_types(df)
        set_data(df, default_path)
        result = load_dataset(default_path)
        print(result)
    except Exception as e:
        print(f"Warning: Could not load default dataset: {e}")
        print("You can still ask questions, but you'll need to load a dataset first.")
else:
    print("No default dataset found. Use load_dataset('path/to/file.csv') to load a dataset.")

while True:
    q = input("\nYou: ")
    if q.lower().strip() == "exit":
        break
    chat_history.append(HumanMessage(content=q))
    resp = None
    last_err = None
    for attempt in range(3):
        try:
            resp = executor.invoke({"query": q, "chat_history": chat_history})
            break
        except Exception as e:
            last_err = e; time.sleep(0.7)
    if resp is None:
        print("Model error:", last_err)
        continue
    try:
        ans = parser.parse(resp["output"])
        print("\nInsight:", ans.answer)
        if ans.chart_path: print("Chart saved →", ans.chart_path)
        if ans.chart_paths: print("Charts:", *ans.chart_paths, sep="\n - ")
        if ans.notices: print("Notices:", *ans.notices, sep="\n - ")
        if ans.next_questions:
            print("\nNext questions to explore:")
            for nq in ans.next_questions: print(" •", nq)
        chat_history.append(AIMessage(content=ans.answer))
    except Exception as e:
        print("Parse error:", e, "\nRaw:", resp.get("output"))
