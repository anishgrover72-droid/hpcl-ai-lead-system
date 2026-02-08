import logging
from typing import List

from common.schemas import CleanDocument, CompanyProfile

logger = logging.getLogger(__name__)


def resolve_companies(clean_documents: List[CleanDocument]) -> List[CompanyProfile]:
    """
    Always return a CompanyProfile for each document
    If company matching fails, generate a synthetic company ID
    """
    try:
        company_profiles = []
        
        for doc in clean_documents:
            try:
                # Extract company name from document (simplified rule-based approach)
                company_name = extract_company_name(doc.cleaned_content, doc.title)
                
                # Generate synthetic company ID if needed
                company_id = f"company_{hash(company_name) % 10000:04d}"
                
                # Extract domain and other info
                domain = extract_domain(company_name)
                industry = extract_industry(doc.cleaned_content)
                
                company_profile = CompanyProfile(
                    company_id=company_id,
                    company_name=company_name,
                    domain=domain,
                    industry=industry,
                    size="Unknown",  # TODO: Implement size detection
                    location="Unknown",  # TODO: Implement location extraction
                    confidence=0.7,  # Default confidence
                    metadata={
                        "source_document": doc.id,
                        "extraction_method": "rule_based"
                    }
                )
                
                company_profiles.append(company_profile)
                
            except Exception as e:
                logger.error(f"Error resolving company for document {doc.id}: {str(e)}")
                # Fallback company profile
                fallback_company = CompanyProfile(
                    company_id=f"fallback_company_{hash(doc.id) % 1000:03d}",
                    company_name="Unknown Company",
                    domain="unknown.com",
                    confidence=0.1,
                    metadata={"fallback": True, "source_document": doc.id}
                )
                company_profiles.append(fallback_company)
        
        logger.info(f"Successfully resolved {len(company_profiles)} company profiles")
        return company_profiles
        
    except Exception as e:
        logger.error(f"Critical error in entity resolution: {str(e)}")
        # Return minimal fallback
        fallback_profile = CompanyProfile(
            company_id="critical_fallback_company",
            company_name="Critical Fallback Company",
            domain="fallback.com",
            confidence=0.0
        )
        return [fallback_profile]


def extract_company_name(content: str, title: str) -> str:
    """Simple rule-based company name extraction"""
    # Look for common patterns in content
    import re
    
    # Check title first
    title_patterns = [
        r'([A-Z][a-z]+ [A-Z][a-z]+(?:\s+(?:Ltd|Inc|Corp|Company|Ltd\.|Inc\.|Corp\.)))',
        r'([A-Z][a-z]+ (?:Manufacturing|Logistics|Construction|Global|ABC|XYZ)[^\s]*)',
    ]
    
    for pattern in title_patterns:
        match = re.search(pattern, title)
        if match:
            return match.group(1).strip()
    
    # Check content
    content_patterns = [
        r'([A-Z][a-z]+ [A-Z][a-z]+(?:\s+(?:Ltd|Inc|Corp|Company)))',
        r'([A-Z][a-z]+ (?:Manufacturing|Logistics|Construction))',
    ]
    
    for pattern in content_patterns:
        match = re.search(pattern, content)
        if match:
            return match.group(1).strip()
    
    # Fallback to generic name
    return f"Company_{hash(content[:50]) % 100:03d}"


def extract_domain(company_name: str) -> str:
    """Generate domain from company name"""
    import re
    # Simple domain generation
    clean_name = re.sub(r'[^a-zA-Z0-9]', '', company_name).lower()
    return f"{clean_name[:15]}.com"


def extract_industry(content: str) -> str:
    """Extract industry from content keywords"""
    industry_keywords = {
        "Manufacturing": ["manufacturing", "production", "factory"],
        "Logistics": ["logistics", "transport", "fleet", "trucking"],
        "Construction": ["construction", "infrastructure", "building"],
        "Technology": ["technology", "software", "digital"],
        "Retail": ["retail", "sales", "store"]
    }
    
    content_lower = content.lower()
    for industry, keywords in industry_keywords.items():
        if any(keyword in content_lower for keyword in keywords):
            return industry
    
    return "Unknown"
