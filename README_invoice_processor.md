# Intelligent Document Processing - Invoice Automation

This project demonstrates how to use OpenAI's GPT-4 for intelligent invoice processing and data extraction from unstructured text.

## Features

- **Structured Data Extraction**: Extract invoice number, date, vendor, amount, line items, and due date
- **Data Validation**: Validate and convert extracted data to proper formats
- **Error Handling**: Comprehensive error handling and logging
- **Batch Processing**: Process multiple invoices simultaneously
- **Enrichment**: Add metadata like processing timestamp and validation status

## Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Setup

1. Clone or download the project files
2. Install required dependencies:

```bash
pip install -r requirements_invoice_processor.txt
```

3. Set up your OpenAI API key:

```python
# Replace with your actual API key
OPENAI_API_KEY = "your-openai-api-key"
```

## Usage

### Basic Usage

```python
from invoice_processor import InvoiceProcessor

# Initialize processor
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
result = processor.extract_invoice_data(invoice_text)
enriched_data = processor.validate_and_enrich(result)

print(json.dumps(enriched_data, indent=2))
```

### Batch Processing

```python
# Process multiple invoices
sample_invoices = [
    invoice_text_1,
    invoice_text_2,
    invoice_text_3
]

results = processor.process_invoice_batch(sample_invoices)
```

## Google Colab

For easy experimentation without local setup, use the Google Colab notebook:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/your-username/genai-workflow-automation/blob/main/invoice_processor_colab.ipynb)

**Direct Link**: [Invoice Processor Colab Notebook](https://colab.research.google.com/github/your-username/genai-workflow-automation/blob/main/invoice_processor_colab.ipynb)

## API Reference

### InvoiceProcessor Class

#### `__init__(api_key: str)`
Initialize the Invoice Processor with OpenAI API key.

#### `extract_invoice_data(invoice_text: str) -> Dict`
Extract structured data from unstructured invoice text using GenAI.

**Parameters:**
- `invoice_text` (str): Raw invoice text content

**Returns:**
- Dict: Extracted invoice data in dictionary format

#### `validate_and_enrich(extracted_data: Dict) -> Dict`
Validate extracted data and enrich with additional information.

**Parameters:**
- `extracted_data` (Dict): Raw extracted data from invoice

**Returns:**
- Dict: Validated and enriched invoice data

#### `process_invoice_batch(invoice_texts: List[str]) -> List[Dict]`
Process multiple invoices in batch.

**Parameters:**
- `invoice_texts` (List[str]): List of invoice text contents

**Returns:**
- List[Dict]: List of processed invoice data

## Output Format

The processor returns data in the following JSON structure:

```json
{
  "invoice_number": "INV-2024-001",
  "date": "2024-01-15",
  "vendor_name": "Tech Solutions Inc.",
  "total_amount": 700.0,
  "due_date": "2024-02-15",
  "line_items": [
    {
      "item": "Software License",
      "quantity": 5.0,
      "price": 100.0
    },
    {
      "item": "Support Services",
      "quantity": 1.0,
      "price": 200.0
    }
  ],
  "processing_timestamp": "2024-01-15T10:30:00.000Z",
  "status": "processed",
  "validation_status": "passed"
}
```

## Error Handling

The system includes comprehensive error handling:

- **JSON Parsing Errors**: Graceful handling of malformed AI responses
- **Data Validation**: Automatic conversion and validation of numeric fields
- **API Errors**: Proper error logging and fallback mechanisms
- **Timeout Handling**: Configurable timeouts for API calls

## Performance Considerations

- **Rate Limiting**: Be aware of OpenAI API rate limits
- **Cost Optimization**: Monitor token usage for cost control
- **Batch Processing**: Use batch processing for better efficiency
- **Caching**: Consider caching results for repeated invoices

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
- Basic invoice processing functionality
- Batch processing support
- Comprehensive error handling
