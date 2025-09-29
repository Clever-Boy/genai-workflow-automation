"""
Workflow Orchestration System
=============================

This module provides a comprehensive workflow orchestration system for managing
complex business processes with dependency resolution, error handling, and parallel execution.

Features:
- Dependency-based workflow execution
- Parallel step execution
- Retry mechanisms with configurable attempts
- Timeout handling
- Comprehensive error handling and logging
- Async/await support for I/O operations

Requirements:
- asyncio
- aiohttp
- logging
- dataclasses
- enum

Usage:
    orchestrator = WorkflowOrchestrator()
    orchestrator.add_step(WorkflowStep(...))
    result = await orchestrator.execute_workflow(initial_data)
"""

import asyncio
import aiohttp
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging
import json
from datetime import datetime

class WorkflowStatus(Enum):
    """Enumeration for workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class StepStatus(Enum):
    """Enumeration for individual step status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class WorkflowStep:
    """Data class representing a workflow step"""
    name: str
    function: Callable
    dependencies: List[str]
    retry_count: int = 3
    timeout: int = 300
    description: str = ""
    required: bool = True

@dataclass
class StepResult:
    """Data class representing the result of a workflow step"""
    step_name: str
    status: StepStatus
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    attempts: int = 0

class WorkflowOrchestrator:
    def __init__(self):
        """
        Initialize the Workflow Orchestrator
        """
        self.steps: Dict[str, WorkflowStep] = {}
        self.logger = logging.getLogger(__name__)
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Workflow execution state
        self.execution_history: List[Dict] = []
    
    def add_step(self, step: WorkflowStep):
        """
        Add a workflow step to the orchestrator
        
        Args:
            step (WorkflowStep): The workflow step to add
        """
        self.steps[step.name] = step
        self.logger.info(f"Added step: {step.name}")
    
    def remove_step(self, step_name: str):
        """
        Remove a workflow step from the orchestrator
        
        Args:
            step_name (str): Name of the step to remove
        """
        if step_name in self.steps:
            del self.steps[step_name]
            self.logger.info(f"Removed step: {step_name}")
    
    def validate_workflow(self) -> List[str]:
        """
        Validate the workflow for circular dependencies and missing steps
        
        Returns:
            List[str]: List of validation errors (empty if valid)
        """
        errors = []
        
        # Check for missing dependencies
        for step_name, step in self.steps.items():
            for dep in step.dependencies:
                if dep not in self.steps:
                    errors.append(f"Step '{step_name}' depends on missing step '{dep}'")
        
        # Check for circular dependencies
        visited = set()
        rec_stack = set()
        
        def has_cycle(step_name):
            visited.add(step_name)
            rec_stack.add(step_name)
            
            for dep in self.steps[step_name].dependencies:
                if dep not in visited:
                    if has_cycle(dep):
                        return True
                elif dep in rec_stack:
                    return True
            
            rec_stack.remove(step_name)
            return False
        
        for step_name in self.steps:
            if step_name not in visited:
                if has_cycle(step_name):
                    errors.append(f"Circular dependency detected involving step '{step_name}'")
        
        return errors
    
    async def execute_workflow(self, initial_data: Dict, workflow_id: str = None) -> Dict:
        """
        Execute workflow with dependency resolution and error handling
        
        Args:
            initial_data (Dict): Initial data for the workflow
            workflow_id (str): Optional workflow identifier
            
        Returns:
            Dict: Workflow execution results
        """
        if not workflow_id:
            workflow_id = f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.logger.info(f"Starting workflow execution: {workflow_id}")
        
        # Validate workflow before execution
        validation_errors = self.validate_workflow()
        if validation_errors:
            self.logger.error(f"Workflow validation failed: {validation_errors}")
            return {
                "workflow_id": workflow_id,
                "status": WorkflowStatus.FAILED.value,
                "error": f"Validation failed: {validation_errors}",
                "results": {}
            }
        
        # Initialize execution state
        completed_steps = set()
        failed_steps = set()
        skipped_steps = set()
        results = {"initial_data": initial_data}
        step_results = {}
        
        start_time = datetime.now()
        
        try:
            while len(completed_steps) + len(failed_steps) + len(skipped_steps) < len(self.steps):
                ready_steps = self._get_ready_steps(completed_steps, failed_steps, skipped_steps)
                
                if not ready_steps:
                    # Check if we can skip optional steps
                    skippable_steps = self._get_skippable_steps(completed_steps, failed_steps, skipped_steps)
                    if skippable_steps:
                        for step_name in skippable_steps:
                            skipped_steps.add(step_name)
                            step_results[step_name] = StepResult(
                                step_name=step_name,
                                status=StepStatus.SKIPPED,
                                result=None
                            )
                        continue
                    else:
                        self.logger.error("Workflow deadlock detected")
                        break
                
                # Execute ready steps in parallel
                tasks = []
                for step_name in ready_steps:
                    task = self._execute_step(step_name, results, workflow_id)
                    tasks.append(task)
                
                step_results_batch = await asyncio.gather(*tasks, return_exceptions=True)
                
                for i, result in enumerate(step_results_batch):
                    step_name = ready_steps[i]
                    if isinstance(result, Exception):
                        failed_steps.add(step_name)
                        step_results[step_name] = StepResult(
                            step_name=step_name,
                            status=StepStatus.FAILED,
                            error=str(result)
                        )
                        self.logger.error(f"Step {step_name} failed: {result}")
                    else:
                        completed_steps.add(step_name)
                        step_results[step_name] = result
                        results[step_name] = result.result
        
        except Exception as e:
            self.logger.error(f"Workflow execution failed: {str(e)}")
            return {
                "workflow_id": workflow_id,
                "status": WorkflowStatus.FAILED.value,
                "error": str(e),
                "results": results,
                "step_results": step_results
            }
        
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        # Determine final status
        if failed_steps:
            status = WorkflowStatus.FAILED.value
        else:
            status = WorkflowStatus.COMPLETED.value
        
        # Create execution record
        execution_record = {
            "workflow_id": workflow_id,
            "status": status,
            "execution_time": execution_time,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "completed_steps": list(completed_steps),
            "failed_steps": list(failed_steps),
            "skipped_steps": list(skipped_steps),
            "results": results,
            "step_results": {name: {
                "status": result.status.value,
                "result": result.result,
                "error": result.error,
                "execution_time": result.execution_time,
                "attempts": result.attempts
            } for name, result in step_results.items()}
        }
        
        self.execution_history.append(execution_record)
        
        return execution_record
    
    def _get_ready_steps(self, completed: set, failed: set, skipped: set) -> List[str]:
        """Get steps that are ready to execute"""
        ready = []
        for name, step in self.steps.items():
            if name in completed or name in failed or name in skipped:
                continue
            
            if all(dep in completed for dep in step.dependencies):
                ready.append(name)
        
        return ready
    
    def _get_skippable_steps(self, completed: set, failed: set, skipped: set) -> List[str]:
        """Get optional steps that can be skipped"""
        skippable = []
        for name, step in self.steps.items():
            if name in completed or name in failed or name in skipped:
                continue
            
            if not step.required and all(dep in completed for dep in step.dependencies):
                skippable.append(name)
        
        return skippable
    
    async def _execute_step(self, step_name: str, context: Dict, workflow_id: str) -> StepResult:
        """Execute a single workflow step"""
        step = self.steps[step_name]
        start_time = datetime.now()
        
        for attempt in range(step.retry_count):
            try:
                self.logger.info(f"Executing step {step_name} (attempt {attempt + 1}/{step.retry_count})")
                
                result = await asyncio.wait_for(
                    step.function(context), 
                    timeout=step.timeout
                )
                
                end_time = datetime.now()
                execution_time = (end_time - start_time).total_seconds()
                
                return StepResult(
                    step_name=step_name,
                    status=StepStatus.COMPLETED,
                    result=result,
                    execution_time=execution_time,
                    attempts=attempt + 1
                )
                
            except asyncio.TimeoutError:
                error_msg = f"Step {step_name} timed out after {step.timeout} seconds"
                if attempt == step.retry_count - 1:
                    end_time = datetime.now()
                    execution_time = (end_time - start_time).total_seconds()
                    return StepResult(
                        step_name=step_name,
                        status=StepStatus.FAILED,
                        error=error_msg,
                        execution_time=execution_time,
                        attempts=attempt + 1
                    )
                self.logger.warning(f"{error_msg}, retrying...")
                
            except Exception as e:
                if attempt == step.retry_count - 1:
                    end_time = datetime.now()
                    execution_time = (end_time - start_time).total_seconds()
                    return StepResult(
                        step_name=step_name,
                        status=StepStatus.FAILED,
                        error=str(e),
                        execution_time=execution_time,
                        attempts=attempt + 1
                    )
                self.logger.warning(f"Step {step_name} failed, retrying: {e}")
    
    def get_execution_history(self) -> List[Dict]:
        """Get the execution history of workflows"""
        return self.execution_history
    
    def get_step_statistics(self) -> Dict:
        """Get statistics about step execution"""
        stats = {
            "total_steps": len(self.steps),
            "step_details": {}
        }
        
        for name, step in self.steps.items():
            stats["step_details"][name] = {
                "dependencies": step.dependencies,
                "retry_count": step.retry_count,
                "timeout": step.timeout,
                "required": step.required,
                "description": step.description
            }
        
        return stats

# Example workflow functions
async def fetch_customer_data(context: Dict) -> Dict:
    """Simulate fetching customer data"""
    await asyncio.sleep(1)  # Simulate API call
    customer_id = context.get("initial_data", {}).get("customer_id", "12345")
    return {"customer_id": customer_id, "name": "John Doe", "email": "john@example.com"}

async def validate_customer(context: Dict) -> Dict:
    """Simulate customer validation"""
    customer_data = context.get("fetch_customer_data", {})
    await asyncio.sleep(0.5)  # Simulate validation
    return {"valid": True, "customer_tier": "premium", "risk_score": 0.1}

async def process_order(context: Dict) -> Dict:
    """Simulate order processing"""
    customer_data = context.get("fetch_customer_data", {})
    validation_data = context.get("validate_customer", {})
    await asyncio.sleep(2)  # Simulate processing
    return {
        "order_id": "ORD-001", 
        "status": "processed",
        "customer_tier": validation_data.get("customer_tier", "standard")
    }

async def send_notification(context: Dict) -> Dict:
    """Simulate sending notification"""
    order_data = context.get("process_order", {})
    await asyncio.sleep(0.5)  # Simulate notification
    return {
        "notification_sent": True, 
        "order_id": order_data.get("order_id"),
        "method": "email"
    }

async def update_inventory(context: Dict) -> Dict:
    """Simulate inventory update"""
    order_data = context.get("process_order", {})
    await asyncio.sleep(1)  # Simulate inventory update
    return {
        "inventory_updated": True,
        "order_id": order_data.get("order_id"),
        "items_reserved": True
    }

def main():
    """
    Example usage of the WorkflowOrchestrator
    """
    async def run_example():
        orchestrator = WorkflowOrchestrator()
        
        # Define workflow steps
        orchestrator.add_step(WorkflowStep(
            name="fetch_customer_data",
            function=fetch_customer_data,
            dependencies=[],
            description="Fetch customer information from database"
        ))
        
        orchestrator.add_step(WorkflowStep(
            name="validate_customer",
            function=validate_customer,
            dependencies=["fetch_customer_data"],
            description="Validate customer account and determine tier"
        ))
        
        orchestrator.add_step(WorkflowStep(
            name="process_order",
            function=process_order,
            dependencies=["fetch_customer_data", "validate_customer"],
            description="Process the customer order"
        ))
        
        orchestrator.add_step(WorkflowStep(
            name="send_notification",
            function=send_notification,
            dependencies=["process_order"],
            description="Send order confirmation notification"
        ))
        
        orchestrator.add_step(WorkflowStep(
            name="update_inventory",
            function=update_inventory,
            dependencies=["process_order"],
            description="Update inventory levels",
            required=False  # Optional step
        ))
        
        # Execute workflow
        print("Executing workflow...")
        result = await orchestrator.execute_workflow({
            "customer_id": "12345",
            "order_items": ["item1", "item2"]
        })
        
        print(f"\nWorkflow Result:")
        print(json.dumps(result, indent=2, default=str))
        
        # Display statistics
        print(f"\nStep Statistics:")
        stats = orchestrator.get_step_statistics()
        print(json.dumps(stats, indent=2))
    
    # Run the example
    asyncio.run(run_example())

if __name__ == "__main__":
    main()

