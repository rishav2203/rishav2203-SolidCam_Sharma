from dataclasses import dataclass
from typing import Dict, Optional

from .config import Config
from .models import Lead
import re

@dataclass
class PartialLead:
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None

class LeadCapture:
    def __init__(self, db_conn):
        self.db = db_conn
        self.pending_leads = {}  # session_id: PartialLead
        self.required_fields = ['name', 'email']
    
    def should_capture_lead(self, message: str) -> bool:
        """Check if the message contains lead capture triggers"""
        triggers = Config.LEAD_CAPTURE_TRIGGERS
        return any(trigger in message.lower() for trigger in triggers)
    
    def init_capture_flow(self) -> str:
        """Initialize the lead capture process"""
        return ("I'd be happy to help with that! Could you please provide:\n" +
                "1. Your name\n2. Email address\n3. Company name\n4. Location (optional)\n" +
                "A SolidCAM representative will contact you with the information you need.")
    
    def is_complete_lead_info(self, message: str, partial_lead: PartialLead) -> bool:
        """Check if the message completes the lead information"""
        # Extract information from message
        self._extract_lead_info(message, partial_lead)
        
        # Check if all required fields are filled
        return all(getattr(partial_lead, field) is not None for field in self.required_fields)
    
    def continue_capture_flow(self, message: str, partial_lead: PartialLead) -> str:
        """Continue the lead capture conversation"""
        self._extract_lead_info(message, partial_lead)
        
        missing_fields = [field for field in self.required_fields if getattr(partial_lead, field) is None]
        
        if missing_fields:
            return f"Could you please provide your {', '.join(missing_fields)}?"
        return "Thank you! A representative will contact you shortly."
    
    def save_lead(self, partial_lead: PartialLead, context_message: str) -> Lead:
        """Save the completed lead to the database"""
        cursor = self.db.cursor()
        cursor.execute(
            "INSERT INTO leads (name, email, company, phone, location) VALUES (?, ?, ?, ?, ?)",
            (partial_lead.name, partial_lead.email, partial_lead.company, 
             partial_lead.phone, partial_lead.location)
        )
        lead_id = cursor.lastrowid
        
        # Save initial interest from the context message
        if context_message:
            cursor.execute(
                "INSERT INTO interests (lead_id, pain_point) VALUES (?, ?)",
                (lead_id, context_message)
            )
        
        self.db.commit()
        return Lead(id=lead_id, name=partial_lead.name, email=partial_lead.email,
                   company=partial_lead.company, phone=partial_lead.phone,
                   location=partial_lead.location)
    
    def _extract_lead_info(self, message: str, partial_lead: PartialLead):
        """Extract lead information from a message"""
        # Extract email
        if not partial_lead.email:
            email_match = re.search(r'[\w\.-]+@[\w\.-]+', message)
            if email_match:
                partial_lead.email = email_match.group(0)
        
        # Extract phone (simple pattern)
        if not partial_lead.phone:
            phone_match = re.search(r'(\d{3}[-\.\s]??\d{3}[-\.\s]??\d{4}|\(\d{3}\)\s*\d{3}[-\.\s]??\d{4}|\d{3}[-\.\s]??\d{4})', message)
            if phone_match:
                partial_lead.phone = phone_match.group(0)
        
        # Extract name (simple heuristic - first capitalized words)
        if not partial_lead.name:
            name_candidates = [word for word in message.split() if word[0].isupper()]
            if len(name_candidates) >= 2:  # Assume first and last name
                partial_lead.name = ' '.join(name_candidates[:2])
            elif name_candidates:
                partial_lead.name = name_candidates[0]
        
        # Extract company (words after 'at' or 'from')
        if not partial_lead.company:
            if ' at ' in message.lower():
                company_part = message.lower().split(' at ')[1]
                partial_lead.company = company_part.split('.')[0].strip()
            elif ' from ' in message.lower():
                company_part = message.lower().split(' from ')[1]
                partial_lead.company = company_part.split('.')[0].strip()
        
        # Extract location (words that look like places)
        if not partial_lead.location:
            # This would be more sophisticated in a real implementation
            location_keywords = ['new york', 'london', 'berlin', 'paris', 'tokyo']
            for loc in location_keywords:
                if loc in message.lower():
                    partial_lead.location = loc
                    break