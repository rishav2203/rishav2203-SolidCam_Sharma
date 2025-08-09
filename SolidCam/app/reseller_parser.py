import re
from pathlib import Path
from typing import List, Dict

class ResellerParser:
    def __init__(self, md_path: str = "data/resellers/solidcam_resellers.md"):
        self.md_path = Path(md_path)
        
    def parse(self) -> List[Dict]:
        """Parse the markdown file into structured reseller data"""
        with open(self.md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        resellers = []
        current_region = None
        
        for line in content.split('\n'):
            # Detect region headers
            region_match = re.match(r'^## (.*)$', line)
            if region_match:
                current_region = region_match.group(1)
                continue
            
            # Parse reseller entries
            reseller_match = re.match(
                r'^- \*\*(.*?)\*\* – (.*?); Phone (.*?); (?:Fax (.*?); )?Email (.*)$', 
                line
            )
            if reseller_match and current_region:
                name = reseller_match.group(1)
                address = reseller_match.group(2)
                phone = reseller_match.group(3)
                email = reseller_match.group(5)
                
                resellers.append({
                    'name': name,
                    'address': address,
                    'phone': phone,
                    'email': email,
                    'region': current_region,
                    'raw_line': line  # Keep original for reference
                })
        
        return resellers

# Example usage:
if __name__ == "__main__":
    parser = ResellerParser()
    resellers = parser.parse()
    print(f"Found {len(resellers)} resellers")