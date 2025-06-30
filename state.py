from langgraph.graph import MessagesState
from typing import Optional, List, Dict, Literal

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Step(BaseModel):
    title: str = ""
    description: str = ""
    status: Literal["pending", "completed"] = "pending"


class Plan(BaseModel):
    goal: str = ""
    thought: str = ""
    steps: List[Step] = []

class Tool(BaseModel):
    name: str = ""
    arguments: Dict = {}
    result: str = ""

class State(MessagesState):
    user_message: str = ""
    plan: Optional[Plan] = None
    observations: List = []
    final_report: str =  ""
    content_and_tools: List[Dict] = [{}]
    workspace: str = ""
    template: str = ""
    

