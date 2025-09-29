# Customer Service Automation - Ticket Classification and Response Generation

This project demonstrates intelligent customer service automation using OpenAI's GPT-4 for ticket classification, priority assignment, and automated response generation.

## Features

- **Automatic Ticket Classification**: Classify tickets into categories (technical, billing, general, feature_request)
- **Priority Assignment**: Assign priority levels (low, medium, high, urgent)
- **Automated Response Generation**: Generate contextual responses based on ticket classification
- **Escalation Rules**: Intelligent escalation based on priority and category
- **Customer Tier Consideration**: Adjust priority based on customer tier (standard, premium, enterprise)
- **Batch Processing**: Process multiple tickets simultaneously

## Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Setup

1. Clone or download the project files
2. Install required dependencies:

```bash
pip install -r requirements_customer_service.txt
```

3. Set up your OpenAI API key:

```python
# Replace with your actual API key
OPENAI_API_KEY = "your-openai-api-key"
```

## Usage

### Basic Usage

```python
from customer_service_automation import CustomerServiceAutomation

# Initialize automation system
cs_automation = CustomerServiceAutomation(api_key="your-openai-api-key")

# Sample ticket text
ticket_text = """
Hi, I'm having trouble logging into my account. I keep getting an error message 
saying 'Invalid credentials' even though I'm sure my password is correct. 
This is urgent as I need to access my account for an important meeting today.
"""

# Process the ticket
classification = cs_automation.classify_ticket(ticket_text, "premium")
response = cs_automation.generate_response({}, classification)
escalate = cs_automation.should_escalate(classification)

print(f"Category: {classification['category']}")
print(f"Priority: {classification['priority']}")
print(f"Response: {response}")
print(f"Escalate: {escalate}")
```

### Batch Processing

```python
# Process multiple tickets
sample_tickets = [
    {
        'id': 'TICKET-001',
        'text': ticket_text_1,
        'customer_tier': 'premium'
    },
    {
        'id': 'TICKET-002',
        'text': ticket_text_2,
        'customer_tier': 'standard'
    }
]

results = cs_automation.process_ticket_batch(sample_tickets)
```

## Google Colab

For easy experimentation without local setup, use the Google Colab notebook:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/your-username/genai-workflow-automation/blob/main/customer_service_automation_colab.ipynb)

**Direct Link**: [Customer Service Automation Colab Notebook](https://colab.research.google.com/github/your-username/genai-workflow-automation/blob/main/customer_service_automation_colab.ipynb)

## API Reference

### CustomerServiceAutomation Class

#### `__init__(api_key: str)`
Initialize the Customer Service Automation system with OpenAI API key.

#### `classify_ticket(ticket_text: str, customer_tier: str = "standard") -> Dict`
Classify support ticket and determine priority and category.

**Parameters:**
- `ticket_text` (str): Customer support ticket content
- `customer_tier` (str): Customer tier (standard, premium, enterprise)

**Returns:**
- Dict: Classification results including category, priority, and suggestions

#### `generate_response(ticket_data: Dict, classification: Dict) -> str`
Generate automated response based on classification.

**Parameters:**
- `ticket_data` (Dict): Original ticket data
- `classification` (Dict): Classification results

**Returns:**
- str: Generated response text

#### `should_escalate(classification: Dict) -> bool`
Determine if ticket should be escalated based on rules.

**Parameters:**
- `classification` (Dict): Classification results

**Returns:**
- bool: True if ticket should be escalated

#### `get_escalation_team(classification: Dict) -> str`
Determine which team should handle the escalation.

**Parameters:**
- `classification` (Dict): Classification results

**Returns:**
- str: Team name for escalation

## Classification Categories

- **Technical**: Technical support issues, bugs, system problems
- **Billing**: Payment issues, subscription problems, refund requests
- **General**: General inquiries, account questions, feedback
- **Feature Request**: Requests for new features or improvements

## Priority Levels

- **Low**: Non-urgent issues, general questions
- **Medium**: Standard support requests
- **High**: Important issues requiring prompt attention
- **Urgent**: Critical issues requiring immediate attention

## Customer Tiers

- **Standard**: Basic customers with standard priority rules
- **Premium**: Premium customers with enhanced priority consideration
- **Enterprise**: Enterprise customers with priority upgrades

## Escalation Rules

The system automatically escalates tickets based on:

- **Priority Level**: Urgent and high priority tickets
- **Category**: Technical and billing issues
- **Customer Tier**: Enterprise customers get priority consideration
- **AI Recommendation**: GPT-4's escalation recommendation

## Output Format

The classification returns data in the following JSON structure:

```json
{
  "category": "technical",
  "priority": "urgent",
  "escalation_needed": true,
  "estimated_resolution_time": "2-4 hours",
  "expertise_level": "intermediate",
  "confidence_score": 0.95,
  "key_issues": ["login problem", "urgent access needed"],
  "suggested_response": "Thank you for contacting our technical support..."
}
```

## Response Templates

The system uses predefined response templates for each category:

- **Technical**: Technical support acknowledgment with investigation timeline
- **Billing**: Billing inquiry response with account review timeline
- **General**: General inquiry acknowledgment with response timeline
- **Feature Request**: Feature request acknowledgment with roadmap consideration

## Configuration

### Escalation Rules

```python
escalation_rules = {
    "urgent": ["billing", "technical"],
    "high": ["billing", "technical"],
}
```

### Response Templates

```python
response_templates = {
    "technical": "Thank you for contacting our technical support...",
    "billing": "Thank you for your billing inquiry...",
    "general": "Thank you for reaching out...",
    "feature_request": "Thank you for your feature request..."
}
```

## Error Handling

- **API Errors**: Graceful handling of OpenAI API failures
- **JSON Parsing**: Robust parsing of AI responses
- **Default Classification**: Fallback classification when processing fails
- **Logging**: Comprehensive logging for debugging and monitoring

## Performance Considerations

- **Rate Limiting**: Respect OpenAI API rate limits
- **Cost Management**: Monitor token usage for cost control
- **Batch Processing**: Use batch processing for efficiency
- **Caching**: Consider caching classifications for similar tickets

## Use Cases

- **Customer Support Teams**: Automate initial ticket triage
- **Help Desk Systems**: Integrate with existing ticketing systems
- **Quality Assurance**: Ensure consistent response quality
- **Analytics**: Analyze ticket patterns and customer needs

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
- Ticket classification functionality
- Automated response generation
- Escalation rules and team assignment
- Batch processing support
