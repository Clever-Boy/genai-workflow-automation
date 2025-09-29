# Workflow Orchestration System

This project provides a comprehensive workflow orchestration system for managing complex business processes with dependency resolution, error handling, and parallel execution.

## Features

- **Dependency-Based Execution**: Execute workflow steps based on dependencies
- **Parallel Processing**: Run independent steps simultaneously for better performance
- **Retry Mechanisms**: Configurable retry attempts for failed steps
- **Timeout Handling**: Prevent steps from running indefinitely
- **Error Handling**: Comprehensive error handling and logging
- **Async Support**: Full async/await support for I/O operations
- **Optional Steps**: Support for optional workflow steps
- **Execution History**: Track workflow execution history and statistics

## Installation

### Prerequisites

- Python 3.8 or higher

### Setup

1. Clone or download the project files
2. Install required dependencies:

```bash
pip install -r requirements_workflow_orchestrator.txt
```

## Usage

### Basic Usage

```python
import asyncio
from workflow_orchestrator import WorkflowOrchestrator, WorkflowStep

# Define workflow functions
async def fetch_customer_data(context: Dict) -> Dict:
    await asyncio.sleep(1)  # Simulate API call
    return {"customer_id": "12345", "name": "John Doe"}

async def process_order(context: Dict) -> Dict:
    customer_data = context.get("fetch_customer_data", {})
    await asyncio.sleep(2)  # Simulate processing
    return {"order_id": "ORD-001", "status": "processed"}

async def send_notification(context: Dict) -> Dict:
    order_data = context.get("process_order", {})
    await asyncio.sleep(0.5)  # Simulate notification
    return {"notification_sent": True}

# Create orchestrator
orchestrator = WorkflowOrchestrator()

# Add workflow steps
orchestrator.add_step(WorkflowStep(
    name="fetch_customer_data",
    function=fetch_customer_data,
    dependencies=[]
))

orchestrator.add_step(WorkflowStep(
    name="process_order",
    function=process_order,
    dependencies=["fetch_customer_data"]
))

orchestrator.add_step(WorkflowStep(
    name="send_notification",
    function=send_notification,
    dependencies=["process_order"]
))

# Execute workflow
async def main():
    result = await orchestrator.execute_workflow({
        "customer_id": "12345",
        "order_items": ["item1", "item2"]
    })
    print(json.dumps(result, indent=2))

asyncio.run(main())
```

## Google Colab

For easy experimentation without local setup, use the Google Colab notebook:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/your-username/genai-workflow-automation/blob/main/workflow_orchestrator_colab.ipynb)

**Direct Link**: [Workflow Orchestrator Colab Notebook](https://colab.research.google.com/github/your-username/genai-workflow-automation/blob/main/workflow_orchestrator_colab.ipynb)

## API Reference

### WorkflowOrchestrator Class

#### `__init__()`
Initialize the Workflow Orchestrator.

#### `add_step(step: WorkflowStep)`
Add a workflow step to the orchestrator.

**Parameters:**
- `step` (WorkflowStep): The workflow step to add

#### `remove_step(step_name: str)`
Remove a workflow step from the orchestrator.

**Parameters:**
- `step_name` (str): Name of the step to remove

#### `validate_workflow() -> List[str]`
Validate the workflow for circular dependencies and missing steps.

**Returns:**
- List[str]: List of validation errors (empty if valid)

#### `execute_workflow(initial_data: Dict, workflow_id: str = None) -> Dict`
Execute workflow with dependency resolution and error handling.

**Parameters:**
- `initial_data` (Dict): Initial data for the workflow
- `workflow_id` (str): Optional workflow identifier

**Returns:**
- Dict: Workflow execution results

### WorkflowStep Class

#### `__init__(name: str, function: Callable, dependencies: List[str], retry_count: int = 3, timeout: int = 300, description: str = "", required: bool = True)`

**Parameters:**
- `name` (str): Unique name for the workflow step
- `function` (Callable): Async function to execute
- `dependencies` (List[str]): List of step names this step depends on
- `retry_count` (int): Number of retry attempts (default: 3)
- `timeout` (int): Timeout in seconds (default: 300)
- `description` (str): Human-readable description
- `required` (bool): Whether the step is required (default: True)

### Enums

#### WorkflowStatus
- `PENDING`: Workflow is waiting to start
- `RUNNING`: Workflow is currently executing
- `COMPLETED`: Workflow completed successfully
- `FAILED`: Workflow failed
- `CANCELLED`: Workflow was cancelled

#### StepStatus
- `PENDING`: Step is waiting to execute
- `RUNNING`: Step is currently executing
- `COMPLETED`: Step completed successfully
- `FAILED`: Step failed
- `SKIPPED`: Step was skipped (optional step)

## Workflow Design Patterns

### Sequential Execution
```python
# Steps execute one after another
step1 -> step2 -> step3
```

### Parallel Execution
```python
# Independent steps execute simultaneously
step1 -> step2
     -> step3
```

### Conditional Execution
```python
# Optional steps can be skipped
step1 -> step2 (required)
     -> step3 (optional)
```

### Complex Dependencies
```python
# Multiple dependencies
step1 -> step3
step2 -> step3
step3 -> step4
```

## Error Handling

### Retry Mechanisms
- Configurable retry attempts per step
- Exponential backoff for retries
- Different retry strategies for different error types

### Timeout Handling
- Per-step timeout configuration
- Graceful timeout handling
- Timeout logging and reporting

### Failure Recovery
- Continue execution of independent steps when others fail
- Skip optional steps when dependencies fail
- Comprehensive error reporting

## Performance Optimization

### Parallel Execution
- Independent steps run simultaneously
- Maximum concurrency for better performance
- Resource utilization optimization

### Resource Management
- Configurable timeouts prevent resource leaks
- Memory-efficient execution
- CPU usage optimization

### Monitoring
- Execution time tracking
- Performance metrics collection
- Resource usage monitoring

## Output Format

The workflow execution returns data in the following JSON structure:

```json
{
  "workflow_id": "workflow_20240115_103000",
  "status": "completed",
  "execution_time": 3.5,
  "start_time": "2024-01-15T10:30:00.000Z",
  "end_time": "2024-01-15T10:30:03.500Z",
  "completed_steps": ["fetch_customer_data", "process_order", "send_notification"],
  "failed_steps": [],
  "skipped_steps": [],
  "results": {
    "initial_data": {"customer_id": "12345"},
    "fetch_customer_data": {"customer_id": "12345", "name": "John Doe"},
    "process_order": {"order_id": "ORD-001", "status": "processed"},
    "send_notification": {"notification_sent": true}
  },
  "step_results": {
    "fetch_customer_data": {
      "status": "completed",
      "result": {"customer_id": "12345", "name": "John Doe"},
      "execution_time": 1.0,
      "attempts": 1
    }
  }
}
```

## Best Practices

### Workflow Design
- Keep steps focused and single-purpose
- Minimize dependencies for better parallelism
- Use descriptive step names and descriptions
- Design for failure and recovery

### Error Handling
- Implement proper error handling in step functions
- Use appropriate retry counts and timeouts
- Log errors for debugging and monitoring
- Design graceful degradation

### Performance
- Optimize step functions for performance
- Use appropriate timeout values
- Monitor execution times and resource usage
- Consider caching for expensive operations

## Use Cases

- **Order Processing**: Multi-step order fulfillment workflows
- **Data Pipelines**: ETL processes with dependencies
- **API Orchestration**: Complex API call sequences
- **Business Processes**: Multi-department workflow automation
- **Microservices**: Service orchestration and coordination

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues:
- Create an issue in the GitHub repository
- Check the documentation
- Review the example notebooks

## Changelog

### Version 1.0.0
- Initial release
- Basic workflow orchestration functionality
- Dependency resolution and parallel execution
- Retry mechanisms and timeout handling
- Comprehensive error handling and logging
