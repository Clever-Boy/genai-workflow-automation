# Code Examples for Generative AI Workflow Automation

import openai
import pandas as pd
import json
from typing import Dict, List
import logging

class InvoiceProcessor:
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
        self.logger = logging.getLogger(__name__)
    
    def extract_invoice_data(self, invoice_text: str) -> Dict:
        """
        Extract structured data from unstructured invoice text using GenAI
        """
        prompt = f"""
        Extract the following information from this invoice text:
        - Invoice Number
        - Date
        - Vendor Name
        - Total Amount
        - Line Items (item, quantity, price)
        - Due Date
        
        Invoice Text: {invoice_text}
        
        Return the data in JSON format.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            extracted_data = json.loads(response.choices[0].message.content)
            self.logger.info(f"Successfully extracted data from invoice")
            return extracted_data
            
        except Exception as e:
            self.logger.error(f"Error extracting invoice data: {str(e)}")
            return {}
    
    def validate_and_enrich(self, extracted_data: Dict) -> Dict:
        """
        Validate extracted data and enrich with additional information
        """
        # Add validation logic
        if 'total_amount' in extracted_data:
            try:
                extracted_data['total_amount'] = float(extracted_data['total_amount'])
            except ValueError:
                extracted_data['total_amount'] = 0.0
        
        # Add enrichment
        extracted_data['processing_timestamp'] = pd.Timestamp.now()
        extracted_data['status'] = 'processed'
        
        return extracted_data

# Usage Example
processor = InvoiceProcessor(api_key="your-openai-api-key")
invoice_text = """
INVOICE #INV-2024-001
Date: 2024-01-15
Vendor: Tech Solutions Inc.
Due Date: 2024-02-15

Line Items:
- Software License: 5 units @ $100.00 = $500.00
- Support Services: 1 month @ $200.00 = $200.00

Total Amount: $700.00
"""

result = processor.extract_invoice_data(invoice_text)
enriched_data = processor.validate_and_enrich(result)
print(json.dumps(enriched_data, indent=2))

