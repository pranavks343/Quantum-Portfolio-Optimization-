"""
Test script for problem specification validation.
Run this to verify everything works.
"""

import json
from schemas.problem import PortfolioProblemSpec, SchedulingProblemSpec
from validation.constraints import validate_problem_spec, check_constraint_feasibility

def test_portfolio_example():
    """Test portfolio example"""
    print("=" * 60)
    print("Testing Portfolio Example")
    print("=" * 60)
    
    with open("examples/portfolio_example.json", "r") as f:
        data = json.load(f)
    
    try:
        spec = PortfolioProblemSpec(**data)
        print("✅ Schema validation passed")
        print(f"   Problem type: {spec.problem_type}")
        print(f"   Items: {len(spec.items)}")
        print(f"   Budget: {spec.budget}")
        print(f"   Constraints: {len(spec.constraints)}")
        
        is_valid, warnings = validate_problem_spec(spec)
        print(f"\n✅ Constraint validation: {'PASSED' if is_valid else 'FAILED'}")
        if warnings:
            print("   Warnings:")
            for warning in warnings:
                print(f"     - {warning}")
        
        feasibility = check_constraint_feasibility(spec)
        print(f"\n✅ Feasibility check:")
        print(f"   Feasible: {feasibility['feasible']}")
        if feasibility['issues']:
            print("   Issues:")
            for issue in feasibility['issues']:
                print(f"     - {issue}")
        if feasibility['suggestions']:
            print("   Suggestions:")
            for suggestion in feasibility['suggestions']:
                print(f"     - {suggestion}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_scheduling_example():
    """Test scheduling example"""
    print("\n" + "=" * 60)
    print("Testing Scheduling Example")
    print("=" * 60)
    
    with open("examples/scheduling_example.json", "r") as f:
        data = json.load(f)
    
    try:
        spec = SchedulingProblemSpec(**data)
        print("✅ Schema validation passed")
        print(f"   Problem type: {spec.problem_type}")
        print(f"   Tasks: {len(spec.tasks)}")
        print(f"   Resources: {spec.resources}")
        print(f"   Constraints: {len(spec.constraints)}")
        
        is_valid, warnings = validate_problem_spec(spec)
        print(f"\n✅ Constraint validation: {'PASSED' if is_valid else 'FAILED'}")
        if warnings:
            print("   Warnings:")
            for warning in warnings:
                print(f"     - {warning}")
        
        feasibility = check_constraint_feasibility(spec)
        print(f"\n✅ Feasibility check:")
        print(f"   Feasible: {feasibility['feasible']}")
        if feasibility['issues']:
            print("   Issues:")
            for issue in feasibility['issues']:
                print(f"     - {issue}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_invalid_examples():
    """Test invalid examples to ensure validation catches errors"""
    print("\n" + "=" * 60)
    print("Testing Invalid Examples (should fail)")
    print("=" * 60)
    
    # Test 1: Duplicate IDs
    print("\n1. Testing duplicate IDs...")
    try:
        invalid_data = {
            "problem_type": "portfolio_selection",
            "items": [
                {"id": "item_1", "name": "Item 1", "expected_return": 0.1, "risk_score": 0.2, "cost": 100},
                {"id": "item_1", "name": "Item 2", "expected_return": 0.1, "risk_score": 0.2, "cost": 100}
            ],
            "budget": 200
        }
        spec = PortfolioProblemSpec(**invalid_data)
        print("   ❌ Should have failed!")
    except Exception as e:
        print(f"   ✅ Correctly caught error: {str(e)[:80]}")
    
    # Test 2: Budget too low
    print("\n2. Testing budget too low...")
    try:
        invalid_data = {
            "problem_type": "portfolio_selection",
            "items": [
                {"id": "item_1", "name": "Item 1", "expected_return": 0.1, "risk_score": 0.2, "cost": 100}
            ],
            "budget": 50
        }
        spec = PortfolioProblemSpec(**invalid_data)
        print("   ❌ Should have failed!")
    except Exception as e:
        print(f"   ✅ Correctly caught error: {str(e)[:80]}")

if __name__ == "__main__":
    test_portfolio_example()
    test_scheduling_example()
    test_invalid_examples()
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
