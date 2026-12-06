"""
AI Extraction Agent for Tender Documents

This module uses OpenAI GPT to intelligently extract structured data from tender documents.
It combines LLM reasoning with traditional extraction as a fallback.
"""

import os
import json
import re
from typing import Dict, Any, Optional, List
from datetime import datetime

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from logger import get_logger

logger = get_logger(__name__)


class AIExtractionAgent:
    """
    Intelligent extraction agent using OpenAI GPT for document understanding.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize the AI extraction agent.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use (default: gpt-4o-mini for cost efficiency)
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model
        self.enabled = OPENAI_AVAILABLE and bool(self.api_key)
        
        if self.enabled:
            # Initialize OpenAI client (new API style)
            self.client = openai.OpenAI(api_key=self.api_key)
            logger.info(f"AI Extraction Agent initialized with model: {model}")
        else:
            self.client = None
            if not OPENAI_AVAILABLE:
                logger.warning("OpenAI library not installed. AI extraction disabled.")
            elif not self.api_key:
                logger.warning("No OpenAI API key found. AI extraction disabled.")
    
    def extract_structured_data(self, document_text: str, max_tokens: int = 3000) -> Optional[Dict[str, Any]]:
        """
        Extract structured tender data using GPT.
        
        Args:
            document_text: Full text of the tender document
            max_tokens: Maximum tokens for GPT response
            
        Returns:
            Dictionary with extracted fields, or None if extraction fails
        """
        if not self.enabled:
            logger.debug("AI extraction not available, skipping")
            return None
        
        try:
            # Truncate document if too long (GPT has context limits)
            # Increased to 25000 characters to capture more detailed specifications
            if len(document_text) > 25000:
                document_text = document_text[:25000] + "\n... [truncated]"
            
            prompt = self._build_extraction_prompt(document_text)
            
            logger.info(f"Calling OpenAI {self.model} for extraction")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting structured information from tender and RFQ documents. Extract data accurately and return valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistent extraction
                max_tokens=max_tokens,
                response_format={"type": "json_object"}  # Force JSON response
            )
            
            result_text = response.choices[0].message.content
            extracted_data = json.loads(result_text)
            
            logger.info("AI extraction successful")
            return self._normalize_extracted_data(extracted_data)
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            return None
        except Exception as e:
            logger.error(f"AI extraction failed: {e}")
            return None
    
    def _build_extraction_prompt(self, document_text: str) -> str:
        """Build the extraction prompt for GPT."""
        return f"""
Extract all relevant information from this tender/RFQ document and return it as JSON.

Required fields (use null if not found):
- tender_id: Extract the reference/identification number from ANY of these:
  - "Tender Number" or "Tender No"
  - "Quotation Number" or "Quotation No" or "Quote No"
  - "Bid Number" or "Bid No"
  - "RFQ Number" or "RFQ No" or "RFQ:"
  - "RFP Number" or "RFP No" or "RFP:"
  - "Reference Number" or "Reference No" or "Ref No"
  - "ITB Number" (Invitation to Bid)
  - "Contract Number" or "Contract No"
  Look for patterns like: RFQ-123, BID-456, T2026/27, QUO-789, 2026-RFP-001, etc.
  Extract the FULL identifier including prefix, number, and suffix.
  Example: "RFQ-0150-26-27", "BID-2026/123", "T-2026-033", "SCMU 05 - 2026/2027"
- tender_name: Title or description of the tender
- organization: Issuing organization name (department, municipality, company)
- closing_date: Submission deadline (ISO format: YYYY-MM-DD if possible)
- scope_of_work: Extract the content from ONE of these sections (whichever exists, in priority order):
  1. "Scope of Work" section
  2. "Specifications" or "Detailed Specifications" section (INCLUDING all table content)
  3. "Requirements" or "Specification Requirements" section
  4. "Terms of Reference" section
  
  **CRITICAL FOR TABLES IN SPECIFICATIONS:**
  - If you find a SPECIFICATION table with columns like "Line", "Item and Description", "Quantity"
  - Extract ALL rows from the table as a formatted string
  - Format each item on a new line with quantity if specified
  - Example format: "1. Adobe Creative Suite licenses (Acrobat Pro and Photoshop) - Subscription-based, annual licenses, per user - Quantity: 5"
  - Include ALL items/services listed in the specification table
  
  Extract the FULL content as a detailed string, including all technical details, quantities, and requirements. Do NOT summarize.
  
- mandatory_criteria: Extract mandatory/compulsory REQUIREMENTS that bidders must meet to qualify. Look for:
  - "Mandatory Requirements" or "Eligibility Criteria" section  
  - "Minimum Requirements" or "Qualification Criteria" section
  - "Stage 1" or "Stage 1: Mandatory Requirements" section
  - Requirements marked as "MUST", "SHALL", "COMPULSORY", or "MANDATORY"
  
  **CRITICAL FOR TABLES IN MANDATORY REQUIREMENTS:**
  - If you find a "Stage 1: Mandatory Requirements" table with columns like "No.", "Requirements", "Status"
  - Extract ALL rows marked as "Mandatory" (ignore "Preferential Points")
  - Each requirement should be a separate item in the array
  - Include BOTH qualification requirements AND document submission requirements
  - Example from table: 
    * "Compliant and Valid Tax Clearance Certificate"
    * "CSD Registration Report"
    * "Completed Pricing Schedule or quotation"
    * "Delivery lead times must be stated by the bidder"
    * "Completed and signed SBD 4 (Declaration of Interest)"
    * "At least One (1) reference letter pertaining to supply/provision of Licenses of a similar nature"
  
  Extract as array of strings. Include ALL mandatory items from Stage 1 tables, qualification requirements, documents to submit, and compliance requirements.
  
- evaluation_criteria: How bids will be evaluated/scored (string with criteria and weightings if available)
- pricing_schedule: Pricing structure, bill of quantities, or cost breakdown (string)
- submission_format: How to submit the bid - format, documents required, delivery method (string)
- deliverables: Expected deliverables, outputs, or items to be supplied (array of strings)
  Look for sections like: "Deliverables", "Expected Outputs", "Items to Supply", "Bill of Quantities"
  Include quantities if specified
  Example format: ["50 x Laptops (HP EliteBook)", "Network installation and configuration", "User training (5 days)", "Monthly reports"]
- compulsory_documents: Extract ONLY additional documents/forms NOT already in mandatory_criteria. Look for:
  - "Required Documents" or "Mandatory Returnable Documents" section (separate from Stage 1)
  - "Compulsory Documents" or "Documents to Submit" section  
  - "Returnable Schedule" or "Submission Requirements" section
  - Additional document requirements outside of Stage 1 Mandatory Requirements
  
  **IMPORTANT:** 
  - Do NOT duplicate items already in mandatory_criteria
  - Only include documents mentioned in SEPARATE sections from Stage 1
  - If all documents are in Stage 1 Mandatory Requirements, this field may be empty or have fewer items
  - Example additional documents: ["Company profile", "Three contactable references", "Proof of banking details on company letterhead", "Certified copy of Company Registration (CK/CIPC)"]
  
  Include specific forms, certificates, declarations from sections OTHER than Stage 1 Mandatory Requirements.
  
- contact_email: Contact email address
- contact_phone: Contact phone number  
- contact_persons: List of contact persons (array of objects with name, role, email, phone)
- address: Physical or postal address (string)
- briefing_session: Details about mandatory briefing/site visit (string with date/time/location)
- estimated_duration: Contract duration or validity period (string)
- budget_amount: Budget amount (number only, no currency symbols)
- budget_currency: Currency code (e.g., ZAR, USD, EUR)
- document_type: Type of document (RFQ, RFP, Tender, ITB, etc.)

IMPORTANT NOTES:
- When you see tables, extract ALL content from them
- Tables often contain critical specifications and requirements
- Format table content as readable text (not as actual table structure)
- Each table row should become a separate list item or line
- Preserve quantities, descriptions, and all details from tables

DOCUMENT TEXT:
{document_text}

Return ONLY valid JSON with the above fields. Use null for fields you cannot find.
"""
    
    def _normalize_extracted_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize and validate extracted data.
        """
        # Convert null to None
        for key, value in data.items():
            if value == "null" or value == "":
                data[key] = None
        
        # Ensure arrays are actually lists
        array_fields = ['mandatory_criteria', 'deliverables', 'compulsory_documents', 'contact_persons']
        for field in array_fields:
            if field in data and data[field] is not None:
                if not isinstance(data[field], list):
                    # If it's a string, try to split or wrap in list
                    if isinstance(data[field], str):
                        data[field] = [data[field]]
                    else:
                        data[field] = []
        
        # Parse closing_date if it's a string
        if data.get('closing_date') and isinstance(data['closing_date'], str):
            data['closing_date'] = self._parse_date(data['closing_date'])
        
        # Ensure budget_amount is a number
        if data.get('budget_amount') and isinstance(data['budget_amount'], str):
            data['budget_amount'] = self._extract_number(data['budget_amount'])
        
        return data
    
    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse various date formats to ISO format."""
        if not date_str:
            return None
        
        # Try ISO format first
        if re.match(r'\d{4}-\d{2}-\d{2}', date_str):
            return date_str
        
        # Try common formats
        formats = [
            '%d/%m/%Y', '%d-%m-%Y', '%Y/%m/%d',
            '%d %B %Y', '%d %b %Y',
            '%B %d, %Y', '%b %d, %Y'
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {date_str}")
        return date_str  # Return original if parsing fails
    
    def _extract_number(self, text: str) -> Optional[float]:
        """Extract numeric value from text."""
        if not text:
            return None
        
        # Remove currency symbols and spaces
        cleaned = re.sub(r'[R$€£,\s]', '', str(text))
        
        try:
            return float(cleaned)
        except ValueError:
            return None
    
    def enhance_extraction(self, traditional_data: Dict[str, Any], document_text: str) -> Dict[str, Any]:
        """
        Enhance traditional extraction results with AI.
        
        Uses AI to fill in gaps where traditional extraction failed or returned None/empty.
        
        Args:
            traditional_data: Results from traditional rule-based extraction
            document_text: Full document text
            
        Returns:
            Enhanced extraction results
        """
        if not self.enabled:
            return traditional_data
        
        ai_data = self.extract_structured_data(document_text)
        
        if not ai_data:
            return traditional_data
        
        # Merge: prefer traditional if it found something, otherwise use AI
        enhanced = traditional_data.copy()
        
        for key, ai_value in ai_data.items():
            trad_value = traditional_data.get(key)
            
            # Use AI value if traditional is None, empty, or empty list
            if trad_value is None or trad_value == '' or trad_value == []:
                if ai_value is not None and ai_value != '' and ai_value != []:
                    enhanced[key] = ai_value
                    logger.debug(f"Enhanced '{key}' with AI extraction")
        
        # Add AI confidence indicator
        enhanced['ai_enhanced'] = True
        
        return enhanced


def create_ai_agent(api_key: Optional[str] = None, model: str = "gpt-4o-mini") -> AIExtractionAgent:
    """
    Factory function to create an AI extraction agent.
    
    Args:
        api_key: OpenAI API key (defaults to environment variable)
        model: Model to use (default: gpt-4o-mini)
        
    Returns:
        Configured AIExtractionAgent instance
    """
    return AIExtractionAgent(api_key=api_key, model=model)
