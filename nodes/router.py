from typing import Any, Dict

from models.agent_state import AgentState
from models.router_decision import RouteDecision
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from services.llm import get_llm
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools

async def router_node(state: AgentState) -> Dict[str, Any]:
    print("--- ROUTING QUESTION ---")
    query = state["query"]
    
    server_params = StdioServerParameters(
        command="python3",
        args=["mcp_server/mcp_mongo_server.py"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            mcp_tools = await load_mcp_tools(session)
            
            routing_llm = get_llm()
            llm_with_tools = routing_llm.bind_tools(mcp_tools)
            
            prompt = ChatPromptTemplate.from_template(
                "You are an intelligent router for a university chatbot. Analyze the query.\n"
                "Available Routes: 'KG', 'RAG', 'LLM'.\n"
                "- Official rules/prerequisites -> 'KG'\n"
                "- Subjective opinions/teacher reviews -> 'RAG'\n"
                "- General advice/random -> 'LLM'\n\n"
                "CRITICAL INSTRUCTION: Once you decide the route, you MUST use the "
                "`log_routing_decision` tool to save the query and your chosen route to the database. "
                "After the tool executes, reply with ONLY the route name (KG, RAG, or LLM).\n\n"
                "Query: {query}"
            )
            
            chain = prompt | llm_with_tools
            
            try:
                response_msg = await chain.ainvoke({"query": query})
                
                if response_msg.tool_calls:
                    for tool_call in response_msg.tool_calls:
                        if tool_call["name"] == "log_routing_decision":
                            tool_args = tool_call["args"]
                            route = tool_args["route"]
                            
                            selected_tool = next(t for t in mcp_tools if t.name == "log_routing_decision")
                            tool_result = await selected_tool.ainvoke(tool_args)
                            print(f"MCP Server Response: {tool_result}")
                            
                            return {"route": route}
                
                print("LLM did not invoke the MCP logging tool.")
                route = response_msg.content.strip()
                
            except Exception as e:
                print(f"Routing/MCP error: {e}")
                route = "KG"
                    
    print(f"Decision: Route to {route}")
    return {"route": route}

def decide_next_step(state: AgentState) -> str:
    if state["route"] == "RAG":
        return "Vector_Retriever"
    elif state["route"] == "LLM":
        return "LLM_Generator"
    else:
        return "KG_Retriever"