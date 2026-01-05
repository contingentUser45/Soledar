"""
Receipt Parser Module
Extracts key information from receipt text using pattern matching
"""

import re
from typing import Dict, Optional


class ReceiptParser:
    """Parse receipt text to extract financial information"""
    
    def __init__(self):
        # Patterns for different receipt fields
        # Improved patterns to handle multi-line gaps and common OCR errors
        self.patterns = {
            'subtotal': [
                r'sub[\s\-]*total[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'sub[\s\-]*total\s*\n\s*[\$sS8B]?\s*(\d+[\.,]\d{2})', # Label above amount
                r'[\$sS8B]?\s*(\d+[\.,]\d{2})\s*\n\s*sub[\s\-]*total', # Amount above label
                r'\bsub\b[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'items\s+total[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
            ],
            'tax': [
                r'\btax[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'sales\s+tax[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'[\$sS8B]?\s*(\d+[\.,]\d{2})\s*\n\s*sales\s+tax', # Amount above label
                r'\bgst\b[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'\bhst\b[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'\bvat\b[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'\btps\s*(\d+[\.,]\d{2})', 
                r'\btvq\s*(\d+[\.,]\d{2})', 
                r'\btotal\s+tax\s*(\d+[\.,]\d{2})',
                r'tax\s*\n\s*(\d+[\.,]\d{2})',
            ],
            'total': [
                r'\btotal[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'[\$sS8B]?\s*(\d+[\.,]\d{2})\s*\n\s*\btotal', # Amount above label
                r'amount\s+due[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'[\$sS8B]?\s*(\d+[\.,]\d{2})\s*\n\s*amount\s+due', # Amount above label
                r'balance\s+due[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'grand\s+total[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r'net\s+total[\s:]*[\$sS8B]?\s*(\d+[\.,]\d{2})',
                r't0tal\s*(\d+[\.,]\d{2})',
                r'pay\s+this\s+amount\s*(\d+[\.,]\d{2})',
            ]
        }
    
    def extract_store_name(self, text: str) -> Optional[str]:
        """
        Extract store name from receipt text.
        Usually found in the first few lines.
        """
        lines = text.strip().split('\n')
        
        # Priority list of common stores (could be expanded)
        common_stores = ['WALMART', 'COSTCO', 'TARGET', 'STARBUCKS', 'MCDONALD', 'SUBWAY', 'KROGER', 'PUBLIX', 'H-E-B']
        
        for line in lines[:8]: # Check slightly more lines
            line_clean = line.strip().upper()
            for store in common_stores:
                if store in line_clean:
                    return line.strip()
            
            # General heuristic for store name
            if (len(line.strip()) > 3 and 
                not re.match(r'^\d+', line.strip()) and 
                not any(x in line_clean for x in ['DATE', 'TIME', 'TEL', 'PHONE', 'STORE #', 'CHECK #'])):
                
                # Further cleaning
                candidate = re.sub(r'[^\w\s\-&\']', '', line).strip()
                if len(candidate) > 3:
                    return candidate
        
        return None
    
    def extract_amount(self, text: str, field_type: str) -> Optional[float]:
        """
        Extract monetary amount for a specific field type.
        
        Args:
            text: Receipt text to parse
            field_type: Type of field ('subtotal', 'tax', 'total')
        
        Returns:
            Extracted amount as float or None if not found
        """
        text_lower = text.lower()
        
        for pattern in self.patterns.get(field_type, []):
            matches = re.finditer(pattern, text_lower, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                try:
                    amount_str = match.group(1).replace(',', '.')
                    amount = float(amount_str)
                    return amount
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def parse_receipt(self, text: str) -> Dict[str, Optional[str]]:
        """
        Parse receipt text and extract all relevant information.
        
        Args:
            text: OCR-extracted text from receipt
        
        Returns:
            Dictionary containing store_name, subtotal, tax, and total
        """
        result = {
            'store_name': None,
            'subtotal': None,
            'tax': None,
            'total': None
        }
        
        # Extract store name
        result['store_name'] = self.extract_store_name(text)
        
        # Extract monetary values
        subtotal = self.extract_amount(text, 'subtotal')
        tax = self.extract_amount(text, 'tax')
        total = self.extract_amount(text, 'total')
        
        # Format amounts as strings with 2 decimal places
        result['subtotal'] = f"${subtotal:.2f}" if subtotal is not None else None
        result['tax'] = f"${tax:.2f}" if tax is not None else None
        result['total'] = f"${total:.2f}" if total is not None else None
        
        return result
    
    def validate_amounts(self, parsed_data: Dict[str, Optional[str]]) -> bool:
        """
        Validate that the extracted amounts make mathematical sense.
        
        Returns:
            True if validation passes, False otherwise
        """
        try:
            subtotal = float(parsed_data['subtotal'].replace('$', '')) if parsed_data['subtotal'] else None
            tax = float(parsed_data['tax'].replace('$', '')) if parsed_data['tax'] else None
            total = float(parsed_data['total'].replace('$', '')) if parsed_data['total'] else None
            
            # If we have all three values, check if they add up (with small tolerance for rounding)
            if subtotal is not None and tax is not None and total is not None:
                expected_total = subtotal + tax
                return abs(expected_total - total) < 0.05  # 5 cent tolerance
            
            return True  # Can't validate if we don't have all values
        except (ValueError, AttributeError):
            return False
