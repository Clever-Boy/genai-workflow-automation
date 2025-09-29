"""
Customer Service Automation - Ticket Classification and Response Generation
==========================================================================

This module provides intelligent customer service automation using OpenAI's GPT-4
for ticket classification, priority assignment, and automated response generation.

Features:
- Automatic ticket classification (technical, billing, general, feature_request)
- Priority assignment (low, medium, high, urgent)
- Automated response generation
- Escalation rules based on priority and category
- Customer tier consideration

Requirements:
- openai
- pandas
- json
- enum

Usage:
    cs_automation = CustomerServiceAutomation(api_key="your-openai-api-key")
    classification = cs_automation.classify_ticket(ticket_text, "premium")
    response = cs_automation.generate_response({}, classification)
    escalate = cs_automation.should_escalate(classification)
"""

import openai
import pandas as pd
from enum import Enum
from typing import Dict, List, Tuple
import json
import logging

class TicketPriority(Enum):
    """Enumeration for ticket priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class TicketCategory(Enum):
    """Enumeration for ticket categories"""
    TECHNICAL = "technical"
    BILLING = "billing"
    GENERAL = "general"
    FEATURE_REQUEST = "feature_request"

class CustomerTier(Enum):
    """Enumeration for customer tiers"""
    STANDARD = "standard"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"

class CustomerServiceAutomation:
    def __init__(self, api_key: str):
        """
        Initialize the Customer Service Automation system
        
        Args:
            api_key (str): OpenAI API key for GPT-4 access
        """
        self.client = openai.OpenAI(api_key=api_key)
        self.logger = logging.getLogger(__name__)
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Define escalation rules
        self.escalation_rules = {
            "urgent": ["billing", "technical"],
            "high": ["billing", "technical"],
        }
        
        # Response templates
        self.response_templates = {
            "technical": "Thank you for contacting our technical support. We've received your technical inquiry and our team will investigate this issue. We'll provide an update within 24 hours.",
            "billing": "Thank you for your billing inquiry. We'll review your account and provide a detailed response within 24 hours. If this is urgent, please call our billing department directly.",
            "general": "Thank you for reaching out. We appreciate your feedback and will get back to you soon with a comprehensive response.",
            "feature_request": "Thank you for your feature request. We'll add this to our product roadmap for consideration. Our product team will review this and provide feedback."
        }
    
    def classify_ticket(self, ticket_text: str, customer_tier: str = "standard") -> Dict:
        """
        Classify support ticket and determine priority and category
        
        Args:
            ticket_text (str): Customer support ticket content
            customer_tier (str): Customer tier (standard, premium, enterprise)
            
        Returns:
            Dict: Classification results including category, priority, and suggestions
        """
        prompt = f"""
        Analyze this customer support ticket and classify it:
        
        Ticket Text: {ticket_text}
        Customer Tier: {customer_tier}
        
        Determine:
        1. Category: technical, billing, general, feature_request
        2. Priority: low, medium, high, urgent
        3. Suggested response template
        4. Escalation needed: yes/no
        5. Estimated resolution time: hours/days
        6. Required expertise level: basic/intermediate/advanced
        
        Consider the customer tier when determining priority:
        - Enterprise customers: Upgrade priority by one level
        - Premium customers: Consider upgrading priority for urgent issues
        - Standard customers: Use standard priority rules
        
        Return in JSON format with the following structure:
        {{
            "category": "string",
            "priority": "string",
            "escalation_needed": "boolean",
            "estimated_resolution_time": "string",
            "expertise_level": "string",
            "confidence_score": "number",
            "key_issues": ["string"],
            "suggested_response": "string"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            classification = json.loads(response.choices[0].message.content)
            self.logger.info(f"Successfully classified ticket: {classification.get('category', 'unknown')}")
            return classification
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing JSON response: {str(e)}")
            return self._get_default_classification()
        except Exception as e:
            self.logger.error(f"Error classifying ticket: {str(e)}")
            return self._get_default_classification()
    
    def generate_response(self, ticket_data: Dict, classification: Dict) -> str:
        """
        Generate automated response based on classification
        
        Args:
            ticket_data (Dict): Original ticket data
            classification (Dict): Classification results
            
        Returns:
            str: Generated response text
        """
        category = classification.get('category', 'general')
        
        # Use suggested response if available, otherwise use template
        if 'suggested_response' in classification and classification['suggested_response']:
            base_response = classification['suggested_response']
        else:
            base_response = self.response_templates.get(category, self.response_templates['general'])
        
        # Add escalation information if needed
        if classification.get('escalation_needed', False):
            escalation_note = "\n\nThis ticket has been escalated to our senior support team for priority handling."
            base_response += escalation_note
        
        # Add estimated resolution time
        if 'estimated_resolution_time' in classification:
            time_note = f"\n\nExpected resolution time: {classification['estimated_resolution_time']}"
            base_response += time_note
        
        return base_response
    
    def should_escalate(self, classification: Dict) -> bool:
        """
        Determine if ticket should be escalated based on rules
        
        Args:
            classification (Dict): Classification results
            
        Returns:
            bool: True if ticket should be escalated
        """
        priority = classification.get('priority', 'low')
        category = classification.get('category', 'general')
        
        # Check escalation rules
        if priority in self.escalation_rules:
            if category in self.escalation_rules[priority]:
                return True
        
        # Additional escalation criteria
        if classification.get('escalation_needed', False):
            return True
        
        return False
    
    def get_escalation_team(self, classification: Dict) -> str:
        """
        Determine which team should handle the escalation
        
        Args:
            classification (Dict): Classification results
            
        Returns:
            str: Team name for escalation
        """
        category = classification.get('category', 'general')
        
        escalation_teams = {
            'technical': 'Senior Technical Support',
            'billing': 'Billing Specialist Team',
            'general': 'Customer Success Manager',
            'feature_request': 'Product Management Team'
        }
        
        return escalation_teams.get(category, 'General Support Team')
    
    def process_ticket_batch(self, tickets: List[Dict]) -> List[Dict]:
        """
        Process multiple tickets in batch
        
        Args:
            tickets (List[Dict]): List of ticket data with 'text' and 'customer_tier' keys
            
        Returns:
            List[Dict]: List of processed ticket results
        """
        results = []
        for i, ticket in enumerate(tickets):
            self.logger.info(f"Processing ticket {i+1}/{len(tickets)}")
            
            ticket_text = ticket.get('text', '')
            customer_tier = ticket.get('customer_tier', 'standard')
            
            classification = self.classify_ticket(ticket_text, customer_tier)
            response = self.generate_response(ticket, classification)
            escalate = self.should_escalate(classification)
            escalation_team = self.get_escalation_team(classification) if escalate else None
            
            result = {
                'ticket_id': ticket.get('id', f'ticket_{i+1}'),
                'classification': classification,
                'response': response,
                'escalate': escalate,
                'escalation_team': escalation_team,
                'processing_timestamp': pd.Timestamp.now().isoformat()
            }
            
            results.append(result)
        
        return results
    
    def _get_default_classification(self) -> Dict:
        """Return default classification when processing fails"""
        return {
            "category": "general",
            "priority": "medium",
            "escalation_needed": False,
            "estimated_resolution_time": "2-3 business days",
            "expertise_level": "basic",
            "confidence_score": 0.0,
            "key_issues": [],
            "suggested_response": "Thank you for contacting us. We'll review your inquiry and get back to you soon."
        }

def main():
    """
    Example usage of the CustomerServiceAutomation system
    """
    # Initialize automation system (replace with your actual API key)
    cs_automation = CustomerServiceAutomation(api_key="your-openai-api-key")
    
    # Sample ticket text
    ticket_text = """
    Hi, I'm having trouble logging into my account. I keep getting an error message 
    saying 'Invalid credentials' even though I'm sure my password is correct. 
    This is urgent as I need to access my account for an important meeting today.
    """
    
    # Process the ticket
    print("Processing customer service ticket...")
    classification = cs_automation.classify_ticket(ticket_text, "premium")
    response = cs_automation.generate_response({}, classification)
    escalate = cs_automation.should_escalate(classification)
    escalation_team = cs_automation.get_escalation_team(classification) if escalate else None
    
    # Display results
    print("\nTicket Classification:")
    print(json.dumps(classification, indent=2))
    print(f"\nGenerated Response:\n{response}")
    print(f"\nEscalate: {escalate}")
    if escalation_team:
        print(f"Escalation Team: {escalation_team}")
    
    # Example batch processing
    sample_tickets = [
        {
            'id': 'TICKET-001',
            'text': ticket_text,
            'customer_tier': 'premium'
        },
        {
            'id': 'TICKET-002',
            'text': "I'd like to request a new feature for the mobile app. Can you add dark mode support?",
            'customer_tier': 'standard'
        },
        {
            'id': 'TICKET-003',
            'text': "There's an error in my billing statement. I was charged twice for the same service.",
            'customer_tier': 'enterprise'
        }
    ]
    
    print("\nProcessing batch of tickets...")
    batch_results = cs_automation.process_ticket_batch(sample_tickets)
    
    for result in batch_results:
        print(f"\nTicket {result['ticket_id']} Results:")
        print(f"Category: {result['classification']['category']}")
        print(f"Priority: {result['classification']['priority']}")
        print(f"Escalate: {result['escalate']}")
        if result['escalation_team']:
            print(f"Escalation Team: {result['escalation_team']}")

if __name__ == "__main__":
    main()

