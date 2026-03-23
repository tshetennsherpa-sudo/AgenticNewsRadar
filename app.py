import streamlit as st
from anthropic import Anthropic
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel, Field
from typing_extensions import Literal
from dotenv import load_dotenv
from search_news import search_news
import os

load_dotenv()

client = Anthropic()
MODEL = "claude-sonnet-4-5"

# Step 2: Define state structure to track input, decision, and output
class State(TypedDict):
    input: str  
    decision: str  
    output: str
    retry_count: int
    messages: list  

# class Route(BaseModel):
#     step: Literal["Technology", "Finance", "Sports"] = Field(None, description="The next step in the routing process")

# Step 3: Function to determine the story genre using AI
def get_router_response(input_text: str, last_category: str = "Technology") -> str:
    """Uses AI model to categorize input into a specific genre."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=100,
        system="""You are a news category classifier. Classify the input into exactly one of these categories:
- Technology: AI, software, hardware, gadgets, startups, cybersecurity
- Finance: stocks, markets, economy, crypto, banking, investing  
- Sports: football, basketball, soccer, athletes, games, scores
- If the query is a follow-up or unclear, return: {last_category}

Reply with only one word: Technology, Finance, or Sports.""",
        messages=[
                
                {"role": "user", "content": input_text}
            ]

    )
    genre = response.content[0].text.strip()
    return genre if genre in ["Technology", "Finance", "Sports"] else last_category

def clean_query(input_text: str, category: str) -> str:
    """Extract a Clean search queryy from natural language input."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=100,
        system="Extract a clean 3-5 word search query from the user input. Return only the search query, nothing else. No punctuation, no explanation.",
        messages=[{"role": "user", "content": f"Category: {category}\nUser input: {input_text}"}]
    )
    return response.content[0].text.strip()

def validate_results(state: State) -> str:
    """Checks if results are good enough or need retry."""
    if state.get("output") and len(state["output"]) > 100 and state["retry_count"] < 2:
        return "pass"
    elif state["retry_count"] >= 2:
        return "pass"  # force pass after 2 retries
    else:
        return "retry"
    
def validator_node(state: State) -> State:
    """Updates retry count if needed."""
   # print(f"VALIDATOR NODE — incrementing retry_count to {state['retry_count'] + 1}") # To check if valditor is working or not
    return {"retry_count": state["retry_count"] + 1}    


# Step 4: Define story generation functions for each genre
def generate_technology_story(state: State):
    """Creates a technology story."""
    query = clean_query(state['input'], "technology")
    results =search_news(f"{query} technology")

    history = []
    for msg in state.get("messages", []):
        if msg["role"] in ["user", "assistant"]:
            history.append({
                "role": msg["role"],
                "content": msg["content"]
            })
    history.append({
        "role": "user",
        "content": f"News articles:\n{results}\n\nUser question: {state['input']}\n\nWrite a news summary."
    })
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system="You are AgenticNewsRadar, a helpful news assistant with memory of the conversation. Use the provided articles to answer accurately.Do not include the category name at the start of your response.",
        messages=history
    )
    return {"output": response.content[0].text,"retry_count": state.get("retry_count", 0)}
   
def generate_finance_story(state: State):
    """Creates a finance story."""
    query = clean_query(state['input'], "finance")
    results =search_news(f"{query} finance")
    
    history = []
    for msg in state.get("messages", []):
        if msg["role"] in ["user", "assistant"]:
            history.append({
                "role": msg["role"],
                "content": msg["content"]
            })
    history.append({
        "role": "user",
        "content": f"News articles:\n{results}\n\nWrite a summary."
    })

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system="You are AgenticNewsRadar, a helpful news assistant with memory of the conversation. Use the provided articles to answer accurately.Do not include the category name at the start of your response.",
        messages=history
    )
    return {"output": response.content[0].text,"retry_count": state.get("retry_count", 0)}
   
def generate_sports_story(state: State):
    """Creates a sports story."""
    query = clean_query(state['input'], "sports")
    results =search_news(f"{query} sports")
    
    history = []
    for msg in state.get("messages", []):
        if msg["role"] in ["user", "assistant"]:
            history.append({
                "role": msg["role"],
                "content": msg["content"]
            })
    history.append({
        "role": "user",
        "content": f"News articles:\n{results}\n\nWrite a summary."
    })


    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system="You are AgenticNewsRadar, a helpful news assistant with memory of the conversation. Use the provided articles to answer accurately.Do not include the category name at the start of your response.",
        messages=history
    )
    return {"output": response.content[0].text,"retry_count": state.get("retry_count", 0)}

# Step 5: Routing function to determine which story function to call
def route_request(state: State):
    """Determines the genre and routes accordingly."""
    last_category = state.get("decision", "Technology")  # default to Technology for first-time queries
    decision = get_router_response(state["input"], last_category)
    return {"decision": decision, "retry_count": state.get("retry_count", 0)}

def route_decision(state: State):
    """Maps the decision to the correct function."""
    return {
        "Technology": "generate_technology_story",
        "Finance": "generate_finance_story",
        "Sports": "generate_sports_story",
    }.get(state["decision"], "generate_sports_story")

# Step 6: Build LangGraph workflow
def build_workflow():
    """Constructs the parallel workflow."""
    workflow = StateGraph(State)
    
    workflow.add_node("route_request", route_request)
    workflow.add_node("generate_technology_story", generate_technology_story)
    workflow.add_node("generate_finance_story", generate_finance_story)
    workflow.add_node("generate_sports_story", generate_sports_story)
    workflow.add_node("validator_node", validator_node)
    

    workflow.add_edge(START, "route_request")
    
    workflow.add_conditional_edges(
        "route_request",
        route_decision,
        {
            "generate_technology_story": "generate_technology_story",
            "generate_finance_story": "generate_finance_story",
            "generate_sports_story": "generate_sports_story",
        },
    )
    workflow.add_edge("generate_technology_story", "validator_node")
    workflow.add_edge("generate_finance_story", "validator_node")
    workflow.add_edge("generate_sports_story", "validator_node")

    workflow.add_conditional_edges(
        "validator_node",
        validate_results,
        {
            "pass": END,
            "retry": "route_request"  # route back to the same story function
        },
    )

    return workflow.compile()


def run_streamlit_app():
    st.set_page_config(page_title="Agentic NewsRadar", layout="wide")

# initialize EVERYTHING first
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Hi! I'm Agentic NewsRadar 🗞️ Ask me about the latest Technology, Finance, or Sports news!"
        })
    if "stats" not in st.session_state:
        st.session_state.stats = {"Technology": 0, "Finance": 0, "Sports": 0}
    if "agent_flow" not in st.session_state:
        st.session_state.agent_flow = []

    # sidebar
        # SIDEBAR
    with st.sidebar:
        st.markdown("### 🗞️ Agentic NewsRadar")
        st.markdown("---")
        st.caption("CATEGORIES")
        
        cats = {
            "Technology": {"color": "#E6F1FB", "text": "#0C447C", "dot": "🔵"},
            "Finance": {"color": "#EAF3DE", "text": "#27500A", "dot": "🟢"},
            "Sports": {"color": "#FAECE7", "text": "#712B13", "dot": "🔴"},
        }
        for cat, style in cats.items():
            count = st.session_state.stats.get(cat, 0)
            st.markdown(f"""
                <div style='display:flex;align-items:center;justify-content:space-between;
                padding:8px 12px;background:{style["color"]};border-radius:8px;
                margin-bottom:6px'>
                    <span style='color:{style["text"]};font-weight:500'>{style["dot"]} {cat}</span>
                    <span style='background:white;color:{style["text"]};padding:2px 8px;
                    border-radius:10px;font-size:12px;font-weight:500'>{count}</span>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.caption("CONVERSATIONS")
        
        # show last 3 user queries as conversation history
        user_msgs = [m["content"] for m in st.session_state.messages if m["role"] == "user"]
        if user_msgs:
            for msg in user_msgs[-3:]:
                st.markdown(f"""
                    <div style='padding:6px 10px;border:0.5px solid #ddd;
                    border-radius:6px;margin-bottom:4px;font-size:12px;
                    color:var(--text-color)'>
                    {msg[:30]}{'...' if len(msg) > 30 else ''}
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.caption("No conversations yet")
        
        st.markdown("---")
        st.markdown("""
            <div style='font-size:11px;color:gray'>
            ● Real-time feed active<br>
            Last sync: just now
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.stats = {"Technology": 0, "Finance": 0, "Sports": 0}
            st.session_state.agent_flow = []
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Hi! I'm Agentic NewsRadar 🗞️ Ask me about the latest Technology, Finance, or Sports news!"
            })
            st.rerun()

    # MAIN LAYOUT — 3 columns
    col_chat, col_panel = st.columns([3, 1])
    
    with col_chat:
        st.markdown("#### Agentic NewsRadar Agent")
        st.caption("Multi-agent · Real-time news · 3 categories")
        st.markdown("---")
        
        # chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                if message["role"] == "assistant":
                   st.markdown(message["content"])
                else:
                   st.write(message["content"])
        
        # quick chips
        st.markdown("**Quick topics:**")
        chip1, chip2, chip3, chip4 = st.columns(4)
        with chip1:
            if st.button("📱 Tech news", use_container_width=True):
                st.session_state.prefill = "Latest technology news today"
        with chip2:
            if st.button("💰 Markets", use_container_width=True):
                st.session_state.prefill = "Latest stock market news today"
        with chip3:
            if st.button("⚽ Sports", use_container_width=True):
                st.session_state.prefill = "Latest sports news today"
        with chip4:
            if st.button("₿ Crypto", use_container_width=True):
                st.session_state.prefill = "Latest Bitcoin crypto news today"
        
        # chat input
        user_input = st.chat_input("Ask me about any news topic...")
        
        # handle prefill from chips
        if "prefill" in st.session_state and st.session_state.prefill:
            user_input = st.session_state.prefill
            st.session_state.prefill = None
        
        if user_input:
            st.session_state.messages.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.write(user_input)
            
            # update agent flow
            st.session_state.agent_flow = [
                {"step": "User input received", "done": True},
                {"step": "Intent classifier", "done": True},
                {"step": "Fetching live news", "done": False},
                {"step": "Summarize results", "done": False},
                {"step": "Return to user", "done": False},
            ]
            
            with st.spinner("Fetching latest news..."):
                workflow = build_workflow()
                recent_history = st.session_state.messages[-4:]
                state = workflow.invoke({
                    "input": user_input,
                    "retry_count": 0,
                    "messages": recent_history
                })
            
            # update agent flow after completion
            st.session_state.agent_flow = [
                {"step": "User input received", "done": True},
                {"step": "Intent classifier", "done": True},
                {"step": "Fetching live news", "done": True},
                {"step": "Summarize results", "done": True},
                {"step": "Return to user", "done": True},
            ]
            
            st.session_state.stats[state['decision']] += 1
            
            response = f"**Category: {state['decision']}**\n\n{state['output']}"
            st.session_state.messages.append({"role": "assistant", "content": response})
            with st.chat_message("assistant"):
                st.write(response)
            
            st.rerun()
    
    with col_panel:
        st.markdown("#### Agent dashboard")
        st.markdown("---")
        
        # query types
        st.caption("QUERY TYPES")
        for cat, count in st.session_state.stats.items():
            col_a, col_b = st.columns([2, 1])
            with col_a:
                st.markdown(f"<small>{cat}</small>", unsafe_allow_html=True)
            with col_b:
                st.markdown(f"<small>**{count} routed**</small>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        # agent flow
        st.caption("CURRENT AGENT FLOW")
        if st.session_state.agent_flow:
            for item in st.session_state.agent_flow:
                dot = "🟢" if item["done"] else "⚪"
                st.markdown(f"<small>{dot} {item['step']}</small>", unsafe_allow_html=True)
        else:
            for step in ["User input received", "Intent classifier", "Route to agent", "Fetch live news", "Summarize results", "Return to user"]:
                st.markdown(f"<small>⚪ {step}</small>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        # session stats
        st.caption("SESSION STATS")
        total = sum(st.session_state.stats.values())
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Queries", total)
        with col_b:
            st.metric("Agents", 3)        
    
    
if __name__ == "__main__":
    run_streamlit_app()