import os
from typing import Annotated, TypedDict, List, Any, Optional
from dotenv import load_dotenv

load_dotenv()

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchRun  # 💡 Added Search Tool
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode, tools_condition  # 💡 Added Native Tool Router
from pydantic import BaseModel, Field

# 1. Define the Structured Output Schema using strings for Groq stability
class EvaluatorOutput(BaseModel):
    feedback: str = Field(description="Critique explaining if criteria are met or what is missing.")
    success_criteria_met: str = Field(description="Must be exactly the string 'true' if criteria are met, or 'false' if not.")
    user_input_needed: str = Field(description="Must be exactly the string 'true' if the user needs to respond, or 'false' if not.")

# 2. Define the Shared State Notebook
class State(TypedDict):
    messages: Annotated[List[Any], add_messages]
    success_criteria: str
    feedback_on_work: Optional[str]
    success_criteria_met: bool
    user_input_needed: bool

class Sidekick:
    def __init__(self):
        self.graph = None

    async def setup(self):
        if not os.environ.get("GROQ_API_KEY"):
            raise ValueError("GROQ_API_KEY environment variable is missing. Check your .env file layout!")

        # Initialize the Search Tool
        search_tool = DuckDuckGoSearchRun()
        tools = [search_tool]
        
        # Initialize Groq Engines
        # 💡 Note: We use the tool-binding feature on the worker model
        worker_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2).bind_tools(tools)
        evaluator_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)
        evaluator_llm_with_output = evaluator_llm.with_structured_output(EvaluatorOutput)

        # ---- NODES ----
        def worker_node(state: State):
            sys_msg = (
                f"You are an expert worker assistant with access to a web search tool. "
                f"Complete the task based on this criteria:\n{state['success_criteria']}\n\n"
                f"CRITICAL: The current year is 2026. If you are asked for current events, news, or fresh statistics, "
                f"append the current month and year (e.g., 'June 2026') to your search query to prevent getting old or cached results. "
                f"Do not guess or use outdated information."
            )
            if state.get("feedback_on_work"):
                sys_msg += f"\n\nYour prior draft was REJECTED by the inspector. Fix this feedback:\n{state['feedback_on_work']}"
            
            # Filter out old system messages to prevent system prompt pollution
            clean_messages = [m for m in state["messages"] if not isinstance(m, SystemMessage)]
            messages = [SystemMessage(content=sys_msg)] + clean_messages
            response = worker_llm.invoke(messages)
            return {"messages": [response]}

        def evaluator_node(state: State):
            # Extract the actual text content of the worker's latest response
            last_response = state["messages"][-1].content
            criteria = state["success_criteria"].strip()
            
            if not criteria:
                eval_prompt = f"""
                The user did not provide any specific success criteria. 
                Simply check if the worker's answer is a helpful, complete, and polite response to the user's query.
                
                Worker's Answer: {last_response}
                """
            else:
                eval_prompt = f"""
                Evaluate the worker's response against the user success criteria.
                Worker's Answer: {last_response}
                Target Success Criteria: {criteria}
                """
                
            eval_result = evaluator_llm_with_output.invoke([HumanMessage(content=eval_prompt)])
            
            is_success = str(eval_result.success_criteria_met).lower() in ("true", "yes", "1")
            is_input_needed = str(eval_result.user_input_needed).lower() in ("true", "yes", "1")
            
            return {
                "messages": [AIMessage(content=f"[Inspector Critique]: {eval_result.feedback}")],
                "feedback_on_work": eval_result.feedback,
                "success_criteria_met": is_success,
                "user_input_needed": is_input_needed
            }

        # ---- ROUTING CONDITIONAL EDGES ----
        def route_evaluation(state: State):
            if state["success_criteria_met"] or state["user_input_needed"]:
                return END
            return "worker"

        # ---- COMPILE THE WORKFLOW ----
        builder = StateGraph(State)
        
        # Add our execution blocks
        builder.add_node("worker", worker_node)
        builder.add_node("tools", ToolNode(tools))  # 💡 Built-in node that executes the search
        builder.add_node("evaluator", evaluator_node)

        # Flow Routing Control
        builder.add_edge(START, "worker")
        
        # 💡 If worker decides to use a tool, go to tools node, otherwise proceed to evaluator
        builder.add_conditional_edges("worker", tools_condition, {"tools": "tools", END: "evaluator"})
        
        # After tools run, return control directly back to worker to digest the data
        builder.add_edge("tools", "worker")
        
        # Evaluator loop routing paths
        builder.add_conditional_edges("evaluator", route_evaluation, {"worker": "worker", END: END})

        self.graph = builder.compile(checkpointer=MemorySaver())

    async def run_superstep(self, message: str, success_criteria: str, history: List[Any]) -> List[Any]:
        config = {
            "configurable": {"thread_id": "project_session"},
            "recursion_limit": 20  # Safety buffer since search adds a step
        }
        initial_state = {
            "messages": [HumanMessage(content=message)],
            "success_criteria": success_criteria,
            "feedback_on_work": None,
            "success_criteria_met": False,
            "user_input_needed": False
        }
        
        result = await self.graph.ainvoke(initial_state, config=config)
        
        # Filter out tool execution system outputs so the final chat UI stays clean
        assistant_responses = [m.content for m in result["messages"] if isinstance(m, AIMessage) and m.content]
        
        new_history = history or []
        new_history.append({"role": "user", "content": message})
        
        if len(assistant_responses) >= 2:
            new_history.append({"role": "assistant", "content": assistant_responses[-2]})  # Worker response
            new_history.append({"role": "assistant", "content": assistant_responses[-1]})  # Inspector response
        elif assistant_responses:
            new_history.append({"role": "assistant", "content": assistant_responses[-1]})
            
        return new_history

    def cleanup(self):
        print("Backend structures flushed successfully.")