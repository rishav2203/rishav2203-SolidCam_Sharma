from typing import List, Dict, Optional
from .models import Reseller
from .config import Config
from .reseller_parser import ResellerParser
class ResellerMatcher:
    def __init__(self, md_path: str):
        self.parser = ResellerParser(md_path)
        self.resellers = self.parser.parse()
    
    def find_resellers(self, region: str = None, country: str = None) -> List[Dict]:
        results = []
        for reseller in self.resellers:
            matches_region = region is None or region.lower() in reseller['region'].lower()
            matches_country = country is None or country.lower() in reseller['address'].lower()
            
            if matches_region and matches_country:
                results.append(reseller)
        return results

    def format_reseller(self, reseller: Dict) -> str:
        return (
            f"**{reseller['name']}**\n"
            f"- Address: {reseller['address']}\n"
            f"- Phone: {reseller['phone']}\n"
            f"- Email: {reseller['email']}\n"
            f"- Region: {reseller['region']}"
        )
    
    def format_reseller_recommendation(self, resellers: List[Reseller]) -> str:
        """Format reseller recommendations for display"""
        if not resellers:
            return "\n\nI couldn't find a reseller in your area. A SolidCAM representative will contact you directly."
        
        response = "\n\nHere are some SolidCAM resellers in your area:\n"
        for reseller in resellers:
            response += f"\n- {reseller.name} ({reseller.regions})"
            response += f"\n  Contact: {reseller.contact} ({reseller.email})"
            if reseller.capabilities:
                response += f"\n  Specialties: {reseller.capabilities}"
            if reseller.languages:
                response += f"\n  Languages: {reseller.languages}"
            response += "\n"
        
        return response