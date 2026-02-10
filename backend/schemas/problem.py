"""
Problem specification schemas using Pydantic.
Supports portfolio selection and scheduling problems.
"""

from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, field_validator, model_validator
from enum import Enum


class ProblemType(str, Enum):
    """Supported problem types"""
    PORTFOLIO_SELECTION = "portfolio_selection"
    SCHEDULING = "scheduling"


class ConstraintOperator(str, Enum):
    """Constraint comparison operators"""
    LE = "<="  # Less than or equal
    GE = ">="  # Greater than or equal
    EQ = "=="  # Equal
    LT = "<"   # Less than
    GT = ">"   # Greater than


class Constraint(BaseModel):
    """A single constraint specification"""
    name: str = Field(..., description="Constraint identifier")
    expression: str = Field(..., description="Mathematical expression (e.g., 'sum(weights) <= 1.0')")
    operator: ConstraintOperator = Field(..., description="Comparison operator")
    value: float = Field(..., description="Right-hand side value")
    description: Optional[str] = Field(None, description="Human-readable description")
    
    @field_validator('expression')
    @classmethod
    def validate_expression(cls, v: str) -> str:
        """Basic expression validation"""
        if not v or not v.strip():
            raise ValueError("Expression cannot be empty")
        # Basic check for common operators
        if any(op in v for op in ['<=', '>=', '==', '<', '>']):
            raise ValueError("Expression should not contain operators (use 'operator' field instead)")
        return v.strip()


class PortfolioItem(BaseModel):
    """A single item in a portfolio selection problem"""
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Item name")
    expected_return: float = Field(..., description="Expected return value")
    risk_score: float = Field(..., ge=0, description="Risk score (non-negative)")
    cost: float = Field(..., ge=0, description="Cost/price (non-negative)")
    category: Optional[str] = Field(None, description="Item category")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @field_validator('id')
    @classmethod
    def validate_id(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("ID cannot be empty")
        return v.strip()


class SchedulingTask(BaseModel):
    """A single task in a scheduling problem"""
    id: str = Field(..., description="Unique task identifier")
    name: str = Field(..., description="Task name")
    duration: float = Field(..., gt=0, description="Task duration (must be positive)")
    priority: int = Field(default=0, description="Task priority (higher = more important)")
    dependencies: List[str] = Field(default_factory=list, description="List of task IDs this task depends on")
    resource_requirements: Optional[Dict[str, float]] = Field(None, description="Resource requirements")
    deadline: Optional[float] = Field(None, gt=0, description="Optional deadline")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @field_validator('id')
    @classmethod
    def validate_id(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("ID cannot be empty")
        return v.strip()
    
    @field_validator('dependencies')
    @classmethod
    def validate_dependencies(cls, v: List[str], info) -> List[str]:
        """Ensure task doesn't depend on itself"""
        if info.data.get('id') in v:
            raise ValueError(f"Task {info.data.get('id')} cannot depend on itself")
        return v


class PortfolioProblemSpec(BaseModel):
    """Portfolio selection problem specification"""
    problem_type: Literal[ProblemType.PORTFOLIO_SELECTION] = ProblemType.PORTFOLIO_SELECTION
    items: List[PortfolioItem] = Field(..., min_length=1, description="List of portfolio items")
    budget: float = Field(..., gt=0, description="Total budget constraint")
    constraints: List[Constraint] = Field(default_factory=list, description="Additional constraints")
    objective: str = Field(
        default="maximize_return",
        description="Objective: 'maximize_return', 'minimize_risk', or 'maximize_sharpe_ratio'"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Problem metadata")
    
    @field_validator('items')
    @classmethod
    def validate_unique_ids(cls, v: List[PortfolioItem]) -> List[PortfolioItem]:
        """Ensure all item IDs are unique"""
        ids = [item.id for item in v]
        if len(ids) != len(set(ids)):
            raise ValueError("All item IDs must be unique")
        return v
    
    @model_validator(mode='after')
    def validate_budget_constraint(self):
        """Ensure budget constraint is reasonable"""
        min_cost = min(item.cost for item in self.items)
        if self.budget < min_cost:
            raise ValueError(f"Budget {self.budget} is less than minimum item cost {min_cost}")
        return self


class SchedulingProblemSpec(BaseModel):
    """Scheduling problem specification"""
    problem_type: Literal[ProblemType.SCHEDULING] = ProblemType.SCHEDULING
    tasks: List[SchedulingTask] = Field(..., min_length=1, description="List of tasks to schedule")
    resources: Optional[Dict[str, float]] = Field(None, description="Available resources")
    constraints: List[Constraint] = Field(default_factory=list, description="Additional constraints")
    objective: str = Field(
        default="minimize_makespan",
        description="Objective: 'minimize_makespan', 'minimize_lateness', etc."
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Problem metadata")
    
    @field_validator('tasks')
    @classmethod
    def validate_unique_ids(cls, v: List[SchedulingTask]) -> List[SchedulingTask]:
        """Ensure all task IDs are unique"""
        ids = [task.id for task in v]
        if len(ids) != len(set(ids)):
            raise ValueError("All task IDs must be unique")
        return v
    
    @model_validator(mode='after')
    def validate_dependencies(self):
        """Ensure all dependencies reference valid task IDs"""
        task_ids = {task.id for task in self.tasks}
        for task in self.tasks:
            for dep_id in task.dependencies:
                if dep_id not in task_ids:
                    raise ValueError(f"Task {task.id} depends on non-existent task {dep_id}")
        return self


class ProblemSpec(BaseModel):
    """Union type for problem specifications"""
    problem_type: ProblemType = Field(..., description="Type of optimization problem")
    
    # Portfolio-specific fields
    items: Optional[List[PortfolioItem]] = None
    budget: Optional[float] = None
    
    # Scheduling-specific fields
    tasks: Optional[List[SchedulingTask]] = None
    resources: Optional[Dict[str, float]] = None
    
    # Common fields
    constraints: List[Constraint] = Field(default_factory=list)
    objective: str = Field(default="default")
    metadata: Optional[Dict[str, Any]] = None
    
    @model_validator(mode='after')
    def validate_problem_type_fields(self):
        """Ensure required fields are present based on problem type"""
        if self.problem_type == ProblemType.PORTFOLIO_SELECTION:
            if not self.items:
                raise ValueError("Portfolio problems require 'items' field")
            if self.budget is None:
                raise ValueError("Portfolio problems require 'budget' field")
        elif self.problem_type == ProblemType.SCHEDULING:
            if not self.tasks:
                raise ValueError("Scheduling problems require 'tasks' field")
        return self
