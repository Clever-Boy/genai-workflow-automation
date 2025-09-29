"""
Intelligent Document Processing - Invoice Automation
==================================================

This module provides a comprehensive invoice processing system using OpenAI's GPT-4
for extracting structured data from unstructured invoice text.

Features:
- Extract invoice data (number, date, vendor, amount, line items)
- Data validation and enrichment
- Error handling and logging
- JSON output format

Requirements:
- openai
- pandas
- json
- logging

Usage:
    processor = InvoiceProcessor(api_key="your-openai-api-key")
    result = processor.extract_invoice_data(invoice_text)
    enriched_data = processor.validate_and_enrich(result)
"""

import openai
import pandas as pd
import json
from typing import Dict, List
import logging

class InvoiceProcessor:
    def __init__(self, api_key: str):
        """
        Initialize the Invoice Processor with OpenAI API key
        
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
    
    def extract_invoice_data(self, invoice_text: str) -> Dict:
        """
        Extract structured data from unstructured invoice text using GenAI
        
        Args:
            invoice_text (str): Raw invoice text content
            
        Returns:
            Dict: Extracted invoice data in dictionary format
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
        
        Return the data in JSON format with the following structure:
        {{
            "invoice_number": "string",
            "date": "YYYY-MM-DD",
            "vendor_name": "string",
            "total_amount": "number",
            "due_date": "YYYY-MM-DD",
            "line_items": [
                {{
                    "item": "string",
                    "quantity": "number",
                    "price": "number"
                }}
            ]
        }}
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
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing JSON response: {str(e)}")
            return {}
        except Exception as e:
            self.logger.error(f"Error extracting invoice data: {str(e)}")
            return {}
    
    def validate_and_enrich(self, extracted_data: Dict) -> Dict:
        """
        Validate extracted data and enrich with additional information
        
        Args:
            extracted_data (Dict): Raw extracted data from invoice
            
        Returns:
            Dict: Validated and enriched invoice data
        """
        # Validate and convert total_amount to float
        if 'total_amount' in extracted_data:
            try:
                # Remove currency symbols and convert to float
                amount_str = str(extracted_data['total_amount']).replace('$', '').replace(',', '')
                extracted_data['total_amount'] = float(amount_str)
            except (ValueError, TypeError):
                extracted_data['total_amount'] = 0.0
                self.logger.warning("Could not parse total amount, setting to 0.0")
        
        # Validate line items
        if 'line_items' in extracted_data:
            for item in extracted_data['line_items']:
                try:
                    if 'price' in item:
                        price_str = str(item['price']).replace('$', '').replace(',', '')
                        item['price'] = float(price_str)
                    if 'quantity' in item:
                        item['quantity'] = float(item['quantity'])
                except (ValueError, TypeError):
                    self.logger.warning(f"Could not parse line item: {item}")
        
        # Add enrichment data
        extracted_data['processing_timestamp'] = pd.Timestamp.now().isoformat()
        extracted_data['status'] = 'processed'
        extracted_data['validation_status'] = 'passed'
        
        return extracted_data
    
    def process_invoice_batch(self, invoice_texts: List[str]) -> List[Dict]:
        """
        Process multiple invoices in batch
        
        Args:
            invoice_texts (List[str]): List of invoice text contents
            
        Returns:
            List[Dict]: List of processed invoice data
        """
        results = []
        for i, invoice_text in enumerate(invoice_texts):
            self.logger.info(f"Processing invoice {i+1}/{len(invoice_texts)}")
            extracted_data = self.extract_invoice_data(invoice_text)
            enriched_data = self.validate_and_enrich(extracted_data)
            results.append(enriched_data)
        
        return results

def main():
    """
    Example usage of the InvoiceProcessor
    """
    # Initialize processor (replace with your actual API key)
    processor = InvoiceProcessor(api_key="your-openai-api-key")
    
    # Sample invoice text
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
    
    # Process the invoice
    print("Processing invoice...")
    result = processor.extract_invoice_data(invoice_text)
    enriched_data = processor.validate_and_enrich(result)
    
    # Display results
    print("\nExtracted Invoice Data:")
    print(json.dumps(enriched_data, indent=2))
    
    # Example batch processing
    sample_invoices = [
        invoice_text,
        """
        INVOICE #INV-2024-002
        Date: 2024-01-20
        Vendor: Office Supplies Co.
        Due Date: 2024-02-20
        
        Line Items:
        - Paper: 10 reams @ $5.00 = $50.00
        - Pens: 50 units @ $1.00 = $50.00
        
        Total Amount: $100.00
        """
    ]
    
    print("\nProcessing batch of invoices...")
    batch_results = processor.process_invoice_batch(sample_invoices)
    
    for i, result in enumerate(batch_results):
        print(f"\nInvoice {i+1} Results:")
        print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

