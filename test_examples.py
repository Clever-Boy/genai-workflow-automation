"""
Test Examples for Generative AI Enterprise Workflow Automation

This script demonstrates how to use the sample data files to test
the different automation modules.
"""

import json
import asyncio
from typing import Dict, List

# Import the modules (make sure they're in your Python path)
try:
    from invoice_processor import InvoiceProcessor
    from customer_service_automation import CustomerServiceAutomation
    from workflow_orchestrator import WorkflowOrchestrator, WorkflowStep
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure the module files are in your Python path")
    exit(1)

def load_sample_data(file_path: str) -> Dict:
    """Load sample data from JSON file"""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Sample data file not found: {file_path}")
        return {}
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON file {file_path}: {e}")
        return {}

def test_invoice_processor(api_key: str = "your-openai-api-key"):
    """Test the invoice processor with sample data"""
    print("=" * 60)
    print("TESTING INVOICE PROCESSOR")
    print("=" * 60)
    
    # Load sample invoices
    sample_data = load_sample_data("sample_data/sample_invoices.json")
    if not sample_data:
        print("No sample invoice data available")
        return
    
    # Initialize processor
    processor = InvoiceProcessor(api_key=api_key)
    
    # Process each sample invoice
    for invoice in sample_data.get("invoices", []):
        print(f"\nProcessing Invoice: {invoice['id']}")
        print("-" * 40)
        
        try:
            # Extract data
            result = processor.extract_invoice_data(invoice["text"])
            enriched_data = processor.validate_and_enrich(result)
            
            # Display results
            print("Extracted Data:")
            print(json.dumps(enriched_data, indent=2))
            
            # Compare with expected output
            expected = invoice.get("expected_output", {})
            if expected:
                print("\nExpected Output:")
                print(json.dumps(expected, indent=2))
                
        except Exception as e:
            print(f"Error processing invoice {invoice['id']}: {e}")

def test_customer_service_automation(api_key: str = "your-openai-api-key"):
    """Test the customer service automation with sample data"""
    print("\n" + "=" * 60)
    print("TESTING CUSTOMER SERVICE AUTOMATION")
    print("=" * 60)
    
    # Load sample tickets
    sample_data = load_sample_data("sample_data/sample_tickets.json")
    if not sample_data:
        print("No sample ticket data available")
        return
    
    # Initialize automation system
    cs_automation = CustomerServiceAutomation(api_key=api_key)
    
    # Process each sample ticket
    for ticket in sample_data.get("tickets", []):
        print(f"\nProcessing Ticket: {ticket['id']}")
        print("-" * 40)
        
        try:
            # Classify ticket
            classification = cs_automation.classify_ticket(
                ticket["text"], 
                ticket["customer_tier"]
            )
            
            # Generate response
            response = cs_automation.generate_response(ticket, classification)
            
            # Check escalation
            escalate = cs_automation.should_escalate(classification)
            
            # Display results
            print(f"Customer Tier: {ticket['customer_tier']}")
            print(f"Category: {classification.get('category', 'unknown')}")
            print(f"Priority: {classification.get('priority', 'unknown')}")
            print(f"Escalate: {escalate}")
            print(f"Response: {response[:100]}...")
            
            # Compare with expected values
            expected_category = ticket.get("expected_category")
            expected_priority = ticket.get("expected_priority")
            
            if expected_category:
                print(f"Expected Category: {expected_category}")
            if expected_priority:
                print(f"Expected Priority: {expected_priority}")
                
        except Exception as e:
            print(f"Error processing ticket {ticket['id']}: {e}")

async def test_workflow_orchestrator():
    """Test the workflow orchestrator with sample data"""
    print("\n" + "=" * 60)
    print("TESTING WORKFLOW ORCHESTRATOR")
    print("=" * 60)
    
    # Load sample workflows
    sample_data = load_sample_data("sample_data/sample_workflows.json")
    if not sample_data:
        print("No sample workflow data available")
        return
    
    # Define example workflow functions
    async def fetch_customer_data(context: Dict) -> Dict:
        await asyncio.sleep(0.1)  # Simulate API call
        customer_id = context.get("initial_data", {}).get("customer_id", "12345")
        return {"customer_id": customer_id, "name": "John Doe", "email": "john@example.com"}
    
    async def validate_customer(context: Dict) -> Dict:
        customer_data = context.get("fetch_customer_data", {})
        await asyncio.sleep(0.1)  # Simulate validation
        return {"valid": True, "customer_tier": "premium", "risk_score": 0.1}
    
    async def process_order(context: Dict) -> Dict:
        customer_data = context.get("fetch_customer_data", {})
        validation_data = context.get("validate_customer", {})
        await asyncio.sleep(0.2)  # Simulate processing
        return {
            "order_id": "ORD-001", 
            "status": "processed",
            "customer_tier": validation_data.get("customer_tier", "standard")
        }
    
    async def send_notification(context: Dict) -> Dict:
        order_data = context.get("process_order", {})
        await asyncio.sleep(0.1)  # Simulate notification
        return {
            "notification_sent": True, 
            "order_id": order_data.get("order_id"),
            "method": "email"
        }
    
    async def update_inventory(context: Dict) -> Dict:
        order_data = context.get("process_order", {})
        await asyncio.sleep(0.1)  # Simulate inventory update
        return {
            "inventory_updated": True,
            "order_id": order_data.get("order_id"),
            "items_reserved": True
        }
    
    # Function mapping
    function_map = {
        "fetch_customer_data": fetch_customer_data,
        "validate_customer": validate_customer,
        "process_order": process_order,
        "send_notification": send_notification,
        "update_inventory": update_inventory
    }
    
    # Test each sample workflow
    for workflow in sample_data.get("workflows", []):
        print(f"\nTesting Workflow: {workflow['name']}")
        print("-" * 40)
        
        try:
            # Create orchestrator
            orchestrator = WorkflowOrchestrator()
            
            # Add workflow steps
            for step_config in workflow["steps"]:
                step = WorkflowStep(
                    name=step_config["name"],
                    function=function_map.get(step_config["function"]),
                    dependencies=step_config["dependencies"],
                    retry_count=step_config.get("retry_count", 3),
                    timeout=step_config.get("timeout", 300),
                    description=step_config.get("description", ""),
                    required=step_config.get("required", True)
                )
                orchestrator.add_step(step)
            
            # Execute workflow
            result = await orchestrator.execute_workflow(
                workflow["initial_data"],
                f"test_{workflow['name']}"
            )
            
            # Display results
            print(f"Status: {result['status']}")
            print(f"Execution Time: {result['execution_time']:.2f} seconds")
            print(f"Completed Steps: {result['completed_steps']}")
            print(f"Failed Steps: {result['failed_steps']}")
            print(f"Skipped Steps: {result['skipped_steps']}")
            
        except Exception as e:
            print(f"Error testing workflow {workflow['name']}: {e}")

def main():
    """Main test function"""
    print("Generative AI Enterprise Workflow Automation - Test Examples")
    print("=" * 80)
    
    # Get API key from user or use placeholder
    api_key = input("Enter your OpenAI API key (or press Enter to use placeholder): ").strip()
    if not api_key:
        api_key = "your-openai-api-key"
        print("Using placeholder API key - some tests may fail")
    
    # Test invoice processor
    test_invoice_processor(api_key)
    
    # Test customer service automation
    test_customer_service_automation(api_key)
    
    # Test workflow orchestrator
    asyncio.run(test_workflow_orchestrator())
    
    print("\n" + "=" * 80)
    print("Testing completed!")
    print("=" * 80)

if __name__ == "__main__":
    main()

