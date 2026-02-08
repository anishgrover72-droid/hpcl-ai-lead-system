import logging
from typing import List

from common.schemas import LeadDossier

logger = logging.getLogger(__name__)

# Mock sales officer database
SALES_OFFICERS = {
    "North": ["Officer A Sharma", "Officer B Kumar"],
    "South": ["Officer C Reddy", "Officer D Nair"],
    "East": ["Officer E Mukherjee", "Officer F Das"],
    "West": ["Officer G Patel", "Officer H Shah"],
    "Central": ["Officer I Singh", "Officer J Verma"]
}


def assign_sales_officers(dossiers: List[LeadDossier]) -> List[LeadDossier]:
    """
    Assign a dummy sales officer if mapping unavailable
    """
    try:
        assigned_dossiers = []
        
        for dossier in dossiers:
            try:
                # Determine region based on company location
                region = determine_region(dossier.company.location)
                
                # Assign sales officer
                sales_officer = get_sales_officer(region, dossier.company.company_id)
                
                # Update dossier metadata with sales officer
                updated_dossier = LeadDossier(
                    company_id=dossier.company_id,
                    company=dossier.company,
                    products=dossier.products,
                    score=dossier.score,
                    signals=dossier.signals,
                    fuel_inference=dossier.fuel_inference,
                    explanation=dossier.explanation,
                    created_at=dossier.created_at,
                    metadata={
                        **(dossier.metadata or {}),
                        "assigned_sales_officer": sales_officer,
                        "assigned_region": region
                    }
                )
                
                assigned_dossiers.append(updated_dossier)
                
            except Exception as e:
                logger.error(f"Error assigning sales officer for dossier {dossier.company_id}: {str(e)}")
                # Add fallback sales officer
                fallback_dossier = LeadDossier(
                    company_id=dossier.company_id,
                    company=dossier.company,
                    products=dossier.products,
                    score=dossier.score,
                    signals=dossier.signals,
                    fuel_inference=dossier.fuel_inference,
                    explanation=dossier.explanation,
                    created_at=dossier.created_at,
                    metadata={
                        **(dossier.metadata or {}),
                        "assigned_sales_officer": "Fallback Officer",
                        "assigned_region": "Unassigned",
                        "routing_error": True
                    }
                )
                assigned_dossiers.append(fallback_dossier)
        
        logger.info(f"Successfully assigned sales officers for {len(assigned_dossiers)} dossiers")
        return assigned_dossiers
        
    except Exception as e:
        logger.error(f"Critical error in routing layer: {str(e)}")
        # Return dossiers with fallback assignments
        for dossier in dossiers:
            dossier.metadata = dossier.metadata or {}
            dossier.metadata["assigned_sales_officer"] = "Critical Fallback Officer"
            dossier.metadata["assigned_region"] = "Critical Error"
        
        return dossiers


def determine_region(location: str) -> str:
    """Determine region from location string"""
    
    if not location or location == "Unknown":
        # Default to Central region if location unknown
        return "Central"
    
    location_lower = location.lower()
    
    # State/region mapping
    region_mapping = {
        "North": ["delhi", "punjab", "haryana", "uttar pradesh", "rajasthan", "jammu", "himachal"],
        "South": ["tamil nadu", "kerala", "karnataka", "andhra", "telangana", "chennai", "bangalore"],
        "East": ["west bengal", "odisha", "bihar", "jharkhand", "kolkata", "bhubaneswar"],
        "West": ["maharashtra", "gujarat", "goa", "madhya pradesh", "mumbai", "pune", "ahmedabad"],
        "Central": ["madhya pradesh", "chhattisgarh", "central"]
    }
    
    for region, states in region_mapping.items():
        if any(state in location_lower for state in states):
            return region
    
    # Default fallback
    return "Central"


def get_sales_officer(region: str, company_id: str) -> str:
    """Get sales officer for a region"""
    
    officers = SALES_OFFICERS.get(region, SALES_OFFICERS["Central"])
    
    # Simple round-robin assignment based on company ID hash
    officer_index = hash(company_id) % len(officers)
    
    return officers[officer_index]


def create_routing_summary(dossiers: List[LeadDossier]) -> dict:
    """Create summary of routing assignments"""
    
    region_counts = {}
    officer_assignments = {}
    
    for dossier in dossiers:
        region = dossier.metadata.get("assigned_region", "Unknown")
        officer = dossier.metadata.get("assigned_sales_officer", "Unknown")
        
        region_counts[region] = region_counts.get(region, 0) + 1
        officer_assignments[officer] = officer_assignments.get(officer, 0) + 1
    
    return {
        "total_dossiers": len(dossiers),
        "regional_distribution": region_counts,
        "officer_workload": officer_assignments,
        "routing_method": "rule_based_with_fallback"
    }
