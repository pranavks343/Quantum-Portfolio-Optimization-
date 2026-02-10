"""
Constraint sanity checks and validation logic.
Validates that constraints are logically consistent and feasible.
"""

from typing import List, Dict, Any
from schemas.problem import (
    ProblemSpec,
    PortfolioProblemSpec,
    SchedulingProblemSpec,
    Constraint,
    ConstraintOperator
)


class ConstraintValidationError(Exception):  
    """Raised when constraint validation fails"""
    pass
 

def validate_portfolio_constraints(spec: PortfolioProblemSpec) -> List[str]:
    """
    Validate portfolio problem constraints for sanity.
    Returns list of warnings (empty if all good).
    """
    warnings = []
    
    # Check budget constraint
    total_max_cost = sum(item.cost for item in spec.items)
    if spec.budget > total_max_cost * 1.5:
        warnings.append(f"Budget ({spec.budget}) is much larger than total item costs ({total_max_cost})")
    
    # Check for conflicting constraints
    budget_constraints = [c for c in spec.constraints if 'budget' in c.name.lower() or 'cost' in c.name.lower()]
    if len(budget_constraints) > 1:
        warnings.append("Multiple budget/cost constraints detected - may be redundant")
    
    # Check constraint values are reasonable
    for constraint in spec.constraints:
        if constraint.operator == ConstraintOperator.GE and constraint.value < 0:
            warnings.append(f"Constraint '{constraint.name}' has negative lower bound")
        if constraint.operator == ConstraintOperator.LE and constraint.value < 0:
            warnings.append(f"Constraint '{constraint.name}' has negative upper bound")
    
    # Check if any items have negative expected returns
    negative_returns = [item for item in spec.items if item.expected_return < 0]
    if negative_returns:
        warnings.append(f"{len(negative_returns)} items have negative expected returns")
    
    return warnings


def validate_scheduling_constraints(spec: SchedulingProblemSpec) -> List[str]:
    """
    Validate scheduling problem constraints for sanity.
    Returns list of warnings (empty if all good).
    """
    warnings = []
    
    # Check for circular dependencies
    task_ids = {task.id for task in spec.tasks}
    visited = set()
    
    def has_cycle(task_id: str, path: set) -> bool:
        if task_id in path:
            return True
        if task_id in visited:
            return False
        
        task = next(t for t in spec.tasks if t.id == task_id)
        path.add(task_id)
        visited.add(task_id)
        
        for dep_id in task.dependencies:
            if has_cycle(dep_id, path.copy()):
                return True
        
        return False
    
    for task in spec.tasks:
        if task.id not in visited:
            if has_cycle(task.id, set()):
                warnings.append(f"Circular dependency detected involving task '{task.id}'")
                break
    
    # Check resource constraints
    if spec.resources:
        for task in spec.tasks:
            if task.resource_requirements:
                for resource, amount in task.resource_requirements.items():
                    if resource in spec.resources:
                        if amount > spec.resources[resource]:
                            warnings.append(
                                f"Task '{task.id}' requires {amount} of '{resource}', "
                                f"but only {spec.resources[resource]} available"
                            )
    
    # Check deadline feasibility
    for task in spec.tasks:
        if task.deadline and task.duration > task.deadline:
            warnings.append(
                f"Task '{task.id}' duration ({task.duration}) exceeds deadline ({task.deadline})"
            )
    
    # Check constraint values
    for constraint in spec.constraints:
        if constraint.operator == ConstraintOperator.GE and constraint.value < 0:
            warnings.append(f"Constraint '{constraint.name}' has negative lower bound")
    
    return warnings


def validate_problem_spec(spec: ProblemSpec) -> tuple[bool, List[str]]:
    """
    Main validation function.
    Returns (is_valid, warnings_list)
    """
    warnings = []
    
    try:
        if isinstance(spec, PortfolioProblemSpec):
            warnings.extend(validate_portfolio_constraints(spec))
        elif isinstance(spec, SchedulingProblemSpec):
            warnings.extend(validate_scheduling_constraints(spec))
        else:
            # Handle generic ProblemSpec
            if spec.problem_type.value == "portfolio_selection":
                portfolio_spec = PortfolioProblemSpec(**spec.model_dump())
                warnings.extend(validate_portfolio_constraints(portfolio_spec))
            elif spec.problem_type.value == "scheduling":
                scheduling_spec = SchedulingProblemSpec(**spec.model_dump())
                warnings.extend(validate_scheduling_constraints(scheduling_spec))
        
        return True, warnings
    
    except Exception as e:
        return False, [f"Validation error: {str(e)}"]


def check_constraint_feasibility(spec: ProblemSpec) -> Dict[str, Any]:
    """
    Check if constraints are feasible (not necessarily optimal).
    Returns feasibility report.
    """
    report = {
        "feasible": True,
        "issues": [],
        "suggestions": []
    }
    
    if isinstance(spec, PortfolioProblemSpec):
        # Check if budget allows at least one item
        affordable_items = [item for item in spec.items if item.cost <= spec.budget]
        if not affordable_items:
            report["feasible"] = False
            report["issues"].append("Budget is too low to select any items")
            min_cost = min(item.cost for item in spec.items)
            report["suggestions"].append(f"Increase budget to at least {min_cost}")
    
    elif isinstance(spec, SchedulingProblemSpec):
        # Check if all dependencies can be satisfied
        task_ids = {task.id for task in spec.tasks}
        for task in spec.tasks:
            for dep_id in task.dependencies:
                if dep_id not in task_ids:
                    report["feasible"] = False
                    report["issues"].append(f"Task {task.id} depends on non-existent task {dep_id}")
    
    return report
