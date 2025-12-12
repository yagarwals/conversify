"""LangGraph agent with MCP tools and Azure OpenAI."""
import logging
from typing import Optional, TypedDict, Annotated
import operator
from contextlib import AsyncExitStack

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from src.util.mcp_utils import load_mcp_tools_from_server
from mcp import ClientSession
# from mcp.client.sse import sse_client

from src.core.config import settings

# Configure logging for verbose output
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """The state of the agent."""
    messages: Annotated[list[AnyMessage], operator.add]


class ConversifyAgent:
    """Simple LangGraph agent using Azure OpenAI and MCP tools."""
    
    def __init__(self):
        """Initialize the agent."""
        self.agent = None
        self.tools = []
        # self.exit_stack = AsyncExitStack()
        self.session: Optional[ClientSession] = None
        self._mcp_ctx = None
        self.llm = None
        self.system_prompt = """You are an intelligent assistant with access to a set of APIs. 
Your goal is to help the user by effectively using these APIs.

When asked a question, analyze if any of the available tools can help answer it.
If multiple steps are required, break down the task and use the tools in the correct order.

Always provide a clear and concise answer based on the tool outputs.
"""
        
    async def initialize(self):
        """Initialize the agent with MCP tools."""
        try:
            # Connect to MCP server and get tools
            self._mcp_ctx = load_mcp_tools_from_server(settings.conversify_mcp_url)
            self.session, self.tools = await self._mcp_ctx.__aenter__()
            
            logger.info(f"Loaded {len(self.tools)} MCP tools: {[t.name for t in self.tools]}")
            
            # Pass settings explicitly to AzureChatOpenAI
            self.llm = AzureChatOpenAI(
                azure_endpoint=settings.azure_openai_endpoint,
                api_key=settings.azure_openai_api_key,
                api_version=settings.azure_openai_api_version,
                azure_deployment=settings.azure_openai_deployment_name,
                temperature=0,
                verbose=True
            )
            
            # Create the graph
            self.agent = self.create_graph()
            logger.info("Agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize agent: {e}")
            await self.cleanup()
            raise

    def create_graph(self):
        """Create the LangGraph state graph."""
        
        # Define nodes
        def call_model(state: AgentState):
            messages = state['messages']
            if self.tools:
                model = self.llm.bind_tools(self.tools)
            else:
                model = self.llm
            response = model.invoke(messages)
            return {"messages": [response]}

        def should_continue(state: AgentState):
            messages = state['messages']
            last_message = messages[-1]
            if last_message.tool_calls:
                return "tools"
            return END

        # Define Graph
        workflow = StateGraph(AgentState)
        workflow.add_node("agent", call_model)
        
        if self.tools:
            tool_node = ToolNode(self.tools)
            workflow.add_node("tools", tool_node)
            workflow.add_edge("tools", "agent")
        
        workflow.add_edge(START, "agent")
        
        if self.tools:
            workflow.add_conditional_edges("agent", should_continue, ["tools", END])
        else:
            workflow.add_edge("agent", END)

        return workflow.compile()

    async def cleanup(self):
        """Cleanup resources."""
        if self._mcp_ctx:
            await self._mcp_ctx.__aexit__(None, None, None)
            self._mcp_ctx = None
        self.session = None
    
    async def ask(self, question: str, system_prompt: Optional[str] = None) -> str:
        """Ask the agent a question."""
        if not self.agent:
            await self.initialize()
        
        logger.info(f"Question: {question}")
        
        # Prepare messages
        messages = []
        # Use provided system prompt or default
        prompt_content = system_prompt if system_prompt else self.system_prompt
        if prompt_content:
            messages.append(SystemMessage(content=prompt_content))
            
        messages.append(HumanMessage(content=question))
        
        # Invoke the agent
        try:
            result = await self.agent.ainvoke(
                {"messages": messages},
                config={"recursion_limit": 50}
            )
            
            logger.info(f"Agent completed with {len(result.get('messages', []))} messages")
            
            # Extract the final message
            messages = result.get("messages", [])
            if messages:
                final_answer = messages[-1].content
                logger.info(f"Answer: {final_answer}")
                return final_answer
            return "No answer"
        except Exception as e:
            import traceback
            logger.error(f"Error during agent execution: {str(e)}")
            logger.error(traceback.format_exc())
            # If session is broken, cleanup
            await self.cleanup()
            return f"Error: {str(e)}"


# Global agent instance
_agent: Optional[ConversifyAgent] = None


async def get_agent() -> ConversifyAgent:
    """Get or create the agent."""
    global _agent
    
    if _agent is None:
        _agent = ConversifyAgent()
        # Initialization happens on first ask or explicitly if needed
        # await _agent.initialize() # Deferred to ask() to handle potential connection issues gracefully on startup
    
    return _agent


async def ask_agent(question: str, system_prompt: Optional[str] = None) -> str:
    """Ask the agent a question."""
    agent = await get_agent()
    return await agent.ask(question, system_prompt)
