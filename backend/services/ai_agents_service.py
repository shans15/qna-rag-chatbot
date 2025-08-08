import logging
import json
from typing import List, Dict, Any, Optional, Callable
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
import asyncio

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import BaseMessage
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.tools.file_management import WriteFileTool, ReadFileTool

from services.llm_factory import LLMFactory
from services.rag_service import RAGService
from config import settings

logger = logging.getLogger(__name__)

@dataclass
class AgentTask:
    """Data class for agent tasks"""
    task_id: str
    agent_type: str
    description: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class BaseAgent(ABC):
    """Abstract base class for AI agents"""
    
    def __init__(self, name: str, llm_provider: str = 'openai'):
        self.name = name
        self.llm_provider = llm_provider
        self.llm = LLMFactory.get_provider(llm_provider).get_chat_model()
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.tools = self._initialize_tools()
        self.agent_executor = self._create_agent_executor()
    
    @abstractmethod
    def _initialize_tools(self) -> List[Tool]:
        """Initialize tools for the agent"""
        pass
    
    @abstractmethod
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the agent"""
        pass
    
    def _create_agent_executor(self) -> AgentExecutor:
        """Create the agent executor"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            MessagesPlaceholder(variable_name="chat_history"),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_functions_agent(self.llm, self.tools, prompt)
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=True,
            max_iterations=10,
            early_stopping_method="generate"
        )
    
    async def execute_task(self, task: str) -> Dict[str, Any]:
        """Execute a task using the agent"""
        try:
            result = await self.agent_executor.ainvoke({"input": task})
            return {
                "success": True,
                "result": result["output"],
                "intermediate_steps": result.get("intermediate_steps", [])
            }
        except Exception as e:
            logger.error(f"Error executing task with {self.name}: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

class ResearchAgent(BaseAgent):
    """Agent specialized in research and information gathering"""
    
    def _initialize_tools(self) -> List[Tool]:
        return [
            DuckDuckGoSearchRun(),
            Tool(
                name="document_search",
                description="Search through uploaded documents for specific information",
                func=self._search_documents
            )
        ]
    
    def _get_system_prompt(self) -> str:
        return """
        You are a research agent specialized in gathering and analyzing information.
        Your role is to:
        1. Search for relevant information using available tools
        2. Analyze and synthesize findings
        3. Provide comprehensive research reports
        4. Cite sources and provide evidence for claims
        
        Always be thorough, accurate, and cite your sources.
        """
    
    def _search_documents(self, query: str) -> str:
        """Search through uploaded documents"""
        try:
            # This would integrate with your RAG service
            rag_service = RAGService()
            # Simplified implementation - in practice, you'd need to initialize the service
            return f"Searched documents for: {query}. Results would be returned here."
        except Exception as e:
            return f"Error searching documents: {str(e)}"

class AnalysisAgent(BaseAgent):
    """Agent specialized in data analysis and insights"""
    
    def _initialize_tools(self) -> List[Tool]:
        return [
            Tool(
                name="analyze_data",
                description="Analyze data and provide insights",
                func=self._analyze_data
            ),
            Tool(
                name="generate_report",
                description="Generate analytical reports",
                func=self._generate_report
            )
        ]
    
    def _get_system_prompt(self) -> str:
        return """
        You are an analysis agent specialized in data analysis and generating insights.
        Your role is to:
        1. Analyze provided data and documents
        2. Identify patterns, trends, and key insights
        3. Generate comprehensive analytical reports
        4. Provide actionable recommendations
        
        Always be analytical, objective, and provide evidence-based insights.
        """
    
    def _analyze_data(self, data: str) -> str:
        """Analyze provided data"""
        # Simplified analysis - in practice, this would use advanced analytics
        return f"Analysis of data: {data[:100]}... Key insights and patterns identified."
    
    def _generate_report(self, analysis: str) -> str:
        """Generate analytical report"""
        return f"Generated comprehensive report based on analysis: {analysis[:100]}..."

class WritingAgent(BaseAgent):
    """Agent specialized in content creation and writing"""
    
    def _initialize_tools(self) -> List[Tool]:
        return [
            WriteFileTool(),
            ReadFileTool(),
            Tool(
                name="improve_content",
                description="Improve and refine written content",
                func=self._improve_content
            )
        ]
    
    def _get_system_prompt(self) -> str:
        return """
        You are a writing agent specialized in content creation and editing.
        Your role is to:
        1. Create high-quality written content
        2. Edit and improve existing content
        3. Adapt writing style to different audiences
        4. Ensure clarity, coherence, and engagement
        
        Always write clearly, engagingly, and appropriately for the target audience.
        """
    
    def _improve_content(self, content: str) -> str:
        """Improve written content"""
        return f"Improved version of content: {content[:100]}... Enhanced for clarity and engagement."

class WorkflowAgent(BaseAgent):
    """Agent specialized in orchestrating multi-step workflows"""
    
    def __init__(self, name: str, llm_provider: str = 'openai'):
        super().__init__(name, llm_provider)
        self.sub_agents = {
            'research': ResearchAgent('research_sub_agent', llm_provider),
            'analysis': AnalysisAgent('analysis_sub_agent', llm_provider),
            'writing': WritingAgent('writing_sub_agent', llm_provider)
        }
    
    def _initialize_tools(self) -> List[Tool]:
        return [
            Tool(
                name="delegate_research",
                description="Delegate research tasks to research agent",
                func=self._delegate_research
            ),
            Tool(
                name="delegate_analysis",
                description="Delegate analysis tasks to analysis agent",
                func=self._delegate_analysis
            ),
            Tool(
                name="delegate_writing",
                description="Delegate writing tasks to writing agent",
                func=self._delegate_writing
            )
        ]
    
    def _get_system_prompt(self) -> str:
        return """
        You are a workflow orchestration agent that coordinates complex multi-step tasks.
        Your role is to:
        1. Break down complex tasks into smaller subtasks
        2. Delegate subtasks to specialized agents
        3. Coordinate the workflow and ensure quality
        4. Synthesize results from multiple agents
        
        Always plan workflows efficiently and ensure high-quality outcomes.
        """
    
    async def _delegate_research(self, task: str) -> str:
        """Delegate research task to research agent"""
        result = await self.sub_agents['research'].execute_task(task)
        return result.get('result', 'Research task completed')
    
    async def _delegate_analysis(self, task: str) -> str:
        """Delegate analysis task to analysis agent"""
        result = await self.sub_agents['analysis'].execute_task(task)
        return result.get('result', 'Analysis task completed')
    
    async def _delegate_writing(self, task: str) -> str:
        """Delegate writing task to writing agent"""
        result = await self.sub_agents['writing'].execute_task(task)
        return result.get('result', 'Writing task completed')

class AIAgentsService:
    """Service for managing AI agents and their tasks"""
    
    def __init__(self):
        self.agents = {
            'research': ResearchAgent('research_agent'),
            'analysis': AnalysisAgent('analysis_agent'),
            'writing': WritingAgent('writing_agent'),
            'workflow': WorkflowAgent('workflow_agent')
        }
        self.tasks = {}
    
    def list_agents(self) -> List[str]:
        """List available agent types"""
        return list(self.agents.keys())
    
    async def create_task(
        self,
        agent_type: str,
        description: str,
        task_id: Optional[str] = None
    ) -> AgentTask:
        """Create a new agent task"""
        if agent_type not in self.agents:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        if task_id is None:
            task_id = f"{agent_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        task = AgentTask(
            task_id=task_id,
            agent_type=agent_type,
            description=description,
            status="created",
            created_at=datetime.now()
        )
        
        self.tasks[task_id] = task
        logger.info(f"Created task {task_id} for agent {agent_type}")
        
        return task
    
    async def execute_task(self, task_id: str) -> AgentTask:
        """Execute an agent task"""
        if task_id not in self.tasks:
            raise ValueError(f"Task not found: {task_id}")
        
        task = self.tasks[task_id]
        task.status = "running"
        
        try:
            agent = self.agents[task.agent_type]
            result = await agent.execute_task(task.description)
            
            task.status = "completed"
            task.completed_at = datetime.now()
            task.result = result
            
            logger.info(f"Completed task {task_id}")
            
        except Exception as e:
            task.status = "failed"
            task.error = str(e)
            logger.error(f"Task {task_id} failed: {str(e)}")
        
        return task
    
    def get_task(self, task_id: str) -> Optional[AgentTask]:
        """Get task by ID"""
        return self.tasks.get(task_id)
    
    def list_tasks(self, agent_type: Optional[str] = None) -> List[AgentTask]:
        """List tasks, optionally filtered by agent type"""
        tasks = list(self.tasks.values())
        
        if agent_type:
            tasks = [task for task in tasks if task.agent_type == agent_type]
        
        return sorted(tasks, key=lambda x: x.created_at, reverse=True)
    
    async def create_and_execute_task(
        self,
        agent_type: str,
        description: str
    ) -> AgentTask:
        """Create and immediately execute a task"""
        task = await self.create_task(agent_type, description)
        return await self.execute_task(task.task_id)