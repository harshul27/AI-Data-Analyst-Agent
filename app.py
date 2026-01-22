# app.py - Streamlit UI for AI Data Analyst
import os
import json
import time
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.messages import HumanMessage, AIMessage

from schema import AnalysisOutput, SYSTEM_PROMPT
from tools import tools, set_data, get_summary, load_dataset
from memory_manager import memory_manager

# Page configuration
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .session-info {
        font-size: 0.85rem;
        color: #666;
        padding: 0.5rem;
        background-color: #f0f0f0;
        border-radius: 5px;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = f"session_{int(time.time())}"

if "executor" not in st.session_state:
    # Initialize LLM and agent
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("⚠️ GOOGLE_API_KEY not found in environment. Please set it in .env file.")
        st.stop()
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            temperature=0.1,
            api_key=api_key
        )
        parser = PydanticOutputParser(pydantic_object=AnalysisOutput)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{query}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]).partial(format_instructions=parser.get_format_instructions())
        
        agent = create_tool_calling_agent(llm, tools, prompt)
        st.session_state["executor"] = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10
        )
        st.session_state["parser"] = parser
    except Exception as e:
        st.error(f"Error initializing AI agent: {str(e)}")
        st.stop()

# Get session memory
session = memory_manager.get_session(st.session_state.session_id)

# Header
st.markdown('<div class="main-header">📊 AI Data Analyst</div>', unsafe_allow_html=True)
st.markdown("**Powered by LangChain + Google Gemini** | Upload your dataset and ask questions!")

# Sidebar
with st.sidebar:
    st.header("📁 Dataset Management")
    
    # Session info
    session_age = session.get_age_formatted()
    st.markdown(f'<div class="session-info">🕐 Session Age: {session_age}</div>', unsafe_allow_html=True)
    
    if session.is_expired():
        st.warning("⚠️ Session expired (1 hour). Memory will be cleared.")
        if st.button("🔄 Reset Session"):
            session.reset()
            st.rerun()
    
    # Dataset upload
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel File",
        type=["csv", "xlsx", "xls"],
        help="Upload your dataset to analyze"
    )
    
    default_path = "data/raw_sales.csv"
    
    # Handle file upload
    if uploaded_file is not None:
        # Save uploaded file
        os.makedirs("data", exist_ok=True)
        upload_path = f"data/upload_{int(time.time())}_{uploaded_file.name}"
        
        with open(upload_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Load dataset
        try:
            import pandas as pd
            if upload_path.endswith('.xlsx') or upload_path.endswith('.xls'):
                df = pd.read_excel(upload_path)
            else:
                df = pd.read_csv(upload_path, low_memory=False)
            
            # Auto-convert types
            from tools import auto_convert_types
            df = auto_convert_types(df)
            
            # Set in tools and session
            set_data(df, upload_path)
            session.data_path = upload_path
            st.session_state["current_df"] = df
            st.session_state["data_path"] = upload_path
            
            st.success(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns")
            
            # Show dataset info
            with st.expander("📋 Dataset Info"):
                summary = get_summary(df)
                st.json(summary)
        
        except Exception as e:
            st.error(f"Error loading file: {str(e)}")
    
    # Load default dataset
    elif "data_path" not in st.session_state and os.path.exists(default_path):
        try:
            result = load_dataset(default_path)
            import pandas as pd
            if default_path.endswith('.xlsx') or default_path.endswith('.xls'):
                df = pd.read_excel(default_path)
            else:
                df = pd.read_csv(default_path, low_memory=False)
            
            from tools import auto_convert_types
            df = auto_convert_types(df)
            set_data(df, default_path)
            st.session_state["current_df"] = df
            st.session_state["data_path"] = default_path
            st.info(f"📂 Using default dataset: {len(df)} rows")
        except Exception as e:
            st.warning(f"Could not load default dataset: {str(e)}")
    
    # Clear session button
    if st.button("🗑️ Clear Chat History"):
        session.clear_history()
        st.success("Chat history cleared!")
        st.rerun()
    
    # Memory info
    st.markdown("---")
    st.markdown("### 💾 Memory Management")
    st.caption(f"Messages in history: {len(session.chat_history)}")
    st.caption(f"Session will auto-refresh after 1 hour")
    
    # Example questions
    st.markdown("---")
    st.markdown("### 💡 Example Questions")
    examples = [
        "What columns are in this dataset?",
        "Show me the average price",
        "What's the distribution of bedrooms?",
        "Show properties with price > 500000",
        "Average price by property type",
        "Price trend over time",
        "Correlation between price and bedrooms"
    ]
    for example in examples:
        if st.button(example, key=f"example_{example}", use_container_width=True):
            st.session_state["query_input"] = example

# Main content area
if "current_df" not in st.session_state:
    st.info("👈 Please upload a dataset or use the default dataset from the sidebar to get started!")
    st.stop()

# Chat interface
st.markdown("---")
st.subheader("💬 Ask Questions About Your Data")

# Query input
query = st.text_input(
    "Enter your question:",
    key="query_input",
    placeholder="e.g., 'What's the average price?', 'Show me price trends', 'Filter properties with price > 500000'",
    label_visibility="collapsed"
)

# Process query
if query:
    with st.spinner("🤔 Analyzing your data..."):
        try:
            # Get chat history from session
            chat_history = session.get_chat_history(max_messages=20)
            
            # Add user message
            user_msg = HumanMessage(content=query)
            session.add_message(user_msg)
            
            # Invoke agent
            response = st.session_state["executor"].invoke({
                "query": query,
                "chat_history": chat_history
            })
            
            # Parse response
            try:
                answer = st.session_state["parser"].parse(response["output"])
                
                # Add AI response to history
                ai_msg = AIMessage(content=answer.answer)
                session.add_message(ai_msg)
                
                # Display results
                st.markdown("### 📊 Analysis Result")
                st.markdown(answer.answer)
                
                # Data preview
                if answer.data_preview:
                    st.markdown("### 📋 Data Preview")
                    import pandas as pd
                    preview_df = pd.DataFrame(answer.data_preview)
                    st.dataframe(preview_df, use_container_width=True, height=300)
                
                # Charts
                if answer.chart_path:
                    st.markdown("### 📈 Chart")
                    if os.path.exists(answer.chart_path):
                        st.image(answer.chart_path, use_container_width=True)
                    else:
                        st.warning(f"Chart not found: {answer.chart_path}")
                
                if answer.chart_paths:
                    st.markdown("### 📈 Charts")
                    cols = st.columns(min(2, len(answer.chart_paths)))
                    for idx, chart_path in enumerate(answer.chart_paths):
                        if os.path.exists(chart_path):
                            with cols[idx % len(cols)]:
                                st.image(chart_path, use_container_width=True)
                        else:
                            st.warning(f"Chart not found: {chart_path}")
                
                # Notices
                if answer.notices:
                    st.markdown("### ⚠️ Notices")
                    for notice in answer.notices:
                        st.info(f"• {notice}")
                
                # Next questions
                if answer.next_questions:
                    st.markdown("### 💡 Suggested Follow-up Questions")
                    for nq in answer.next_questions:
                        if st.button(nq, key=f"next_{nq}", use_container_width=True):
                            st.session_state["query_input"] = nq
                            st.rerun()
            
            except Exception as parse_error:
                st.error(f"Error parsing response: {str(parse_error)}")
                st.code(response.get("output", "No output"), language="text")
        
        except Exception as e:
            st.error(f"Error processing query: {str(e)}")
            import traceback
            with st.expander("Error Details"):
                st.code(traceback.format_exc())

# Chat history display
if len(session.chat_history) > 0:
    st.markdown("---")
    with st.expander("📜 Chat History", expanded=False):
        for i, msg in enumerate(session.chat_history[-10:]):  # Show last 10 messages
            if isinstance(msg, HumanMessage):
                st.markdown(f"**You:** {msg.content}")
            elif isinstance(msg, AIMessage):
                st.markdown(f"**AI:** {msg.content}")
            if i < len(session.chat_history) - 1:
                st.markdown("---")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>AI Data Analyst | Session refreshes after 1 hour | Memory: {message_count} messages</p>
    </div>
    """.format(message_count=len(session.chat_history)),
    unsafe_allow_html=True
)

# Cleanup expired sessions periodically
if "last_cleanup" not in st.session_state:
    st.session_state.last_cleanup = time.time()

if time.time() - st.session_state.last_cleanup > 300:  # Every 5 minutes
    memory_manager.cleanup_expired()
    st.session_state.last_cleanup = time.time()
