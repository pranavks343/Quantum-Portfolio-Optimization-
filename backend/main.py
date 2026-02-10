from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import yaml
import os
from typing import Union

from schemas.problem import ProblemSpec, PortfolioProblemSpec, SchedulingProblemSpec
from validation.constraints import validate_problem_spec, check_constraint_feasibility

app = FastAPI(title="Quantum Optimization API")

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Hello from Quantum Optimization Backend!"}

@app.get("/health")
async def health():
    return {"status": "healthy", "phase": "1"}

@app.post("/api/validate", response_model=dict)
async def validate_problem(
    spec: Union[PortfolioProblemSpec, SchedulingProblemSpec]
):
    """
    Validate a problem specification.
    Returns validation results with warnings.
    """
    try:
        is_valid, warnings = validate_problem_spec(spec)
        feasibility = check_constraint_feasibility(spec)
        
        return {
            "valid": is_valid,
            "warnings": warnings,
            "feasibility": feasibility,
            "problem_type": spec.problem_type.value
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")

@app.post("/api/validate/json")
async def validate_from_json(
    file: UploadFile = File(...)
):
    """
    Validate a problem specification from uploaded JSON file.
    """
    try:
        content = await file.read()
        data = json.loads(content)
        
        # Determine problem type and create appropriate spec
        problem_type = data.get("problem_type")
        if problem_type == "portfolio_selection":
            spec = PortfolioProblemSpec(**data)
        elif problem_type == "scheduling":
            spec = SchedulingProblemSpec(**data)
        else:
            raise ValueError(f"Unknown problem type: {problem_type}")
        
        is_valid, warnings = validate_problem_spec(spec)
        feasibility = check_constraint_feasibility(spec)
        
        return {
            "valid": is_valid,
            "warnings": warnings,
            "feasibility": feasibility,
            "problem_type": spec.problem_type.value
        }
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")

@app.post("/api/validate/yaml")
async def validate_from_yaml(
    file: UploadFile = File(...)
):
    """
    Validate a problem specification from uploaded YAML file.
    """
    try:
        content = await file.read()
        data = yaml.safe_load(content)
        
        # Determine problem type and create appropriate spec
        problem_type = data.get("problem_type")
        if problem_type == "portfolio_selection":
            spec = PortfolioProblemSpec(**data)
        elif problem_type == "scheduling":
            spec = SchedulingProblemSpec(**data)
        else:
            raise ValueError(f"Unknown problem type: {problem_type}")
        
        is_valid, warnings = validate_problem_spec(spec)
        feasibility = check_constraint_feasibility(spec)
        
        return {
            "valid": is_valid,
            "warnings": warnings,
            "feasibility": feasibility,
            "problem_type": spec.problem_type.value
        }
    except yaml.YAMLError as e:
        raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")

@app.get("/api/examples/portfolio")
async def get_portfolio_example():
    """Get example portfolio problem specification"""
    example_path = os.path.join(os.path.dirname(__file__), "examples", "portfolio_example.json")
    with open(example_path, "r") as f:
        return json.load(f)

@app.get("/api/examples/scheduling")
async def get_scheduling_example():
    """Get example scheduling problem specification"""
    example_path = os.path.join(os.path.dirname(__file__), "examples", "scheduling_example.json")
    with open(example_path, "r") as f:
        return json.load(f)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)