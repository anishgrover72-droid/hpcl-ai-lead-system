import logging
from typing import List

from common.schemas import (
    CompanyProfile, Signal, FuelInference, LeadScore, LeadDossier
)

logger = logging.getLogger(__name__)


def create_lead_dossiers(
    company_profiles: List[CompanyProfile],
    signals: List[Signal],
    fuel_inferences: List[FuelInference],
    lead_scores: List[LeadScore]
) -> List[LeadDossier]:
    """
    Always produce a LeadDossier
    Must include: company, products, score, explanation
    """
    try:
        dossiers = []
        
        for company in company_profiles:
            try:
                # Get company-specific data
                company_signals = [s for s in signals if s.company_id == company.company_id]
                fuel_inference = next((f for f in fuel_inferences if f.company_id == company.company_id), None)
                lead_score = next((s for s in lead_scores if s.company_id == company.company_id), None)
                
                # Create dossier
                dossier = create_dossier(company, company_signals, fuel_inference, lead_score)
                dossiers.append(dossier)
                
            except Exception as e:
                logger.error(f"Error creating dossier for company {company.company_id}: {str(e)}")
                # Fallback dossier
                fallback_dossier = create_fallback_dossier(company)
                dossiers.append(fallback_dossier)
        
        logger.info(f"Successfully created {len(dossiers)} lead dossiers")
        return dossiers
        
    except Exception as e:
        logger.error(f"Critical error in dossier creation: {str(e)}")
        # Return minimal fallback dossier
        fallback_dossier = LeadDossier(
            company_id="critical_fallback",
            company=CompanyProfile(
                company_id="critical_fallback",
                company_name="Critical Fallback Company",
                domain="fallback.com"
            ),
            products=["Diesel", "Petrol", "LPG"],
            score=LeadScore(
                company_id="critical_fallback",
                score=30.0,
                why_now="Critical fallback dossier",
                key_signals=["System error"],
                risk_factors=["Critical processing error"],
                recommendation="Immediate manual review"
            ),
            signals=[],
            fuel_inference=FuelInference(
                company_id="critical_fallback",
                top_products=["Diesel", "Petrol", "LPG"],
                confidence_scores=[0.6, 0.5, 0.4],
                reasoning="Critical fallback inference"
            ),
            explanation="Critical fallback dossier due to system error"
        )
        return [fallback_dossier]


def create_dossier(
    company: CompanyProfile,
    signals: List[Signal],
    fuel_inference: FuelInference,
    lead_score: LeadScore
) -> LeadDossier:
    """Create a lead dossier for a single company"""
    
    # Extract products from fuel inference
    products = fuel_inference.top_products if fuel_inference else ["Diesel", "Petrol", "LPG"]
    
    # Generate comprehensive explanation
    explanation = generate_dossier_explanation(company, signals, fuel_inference, lead_score)
    
    return LeadDossier(
        company_id=company.company_id,
        company=company,
        products=products,
        score=lead_score,
        signals=signals,
        fuel_inference=fuel_inference or create_default_fuel_inference(company),
        explanation=explanation,
        metadata={
            "signal_count": len(signals),
            "product_count": len(products),
            "dossier_version": "1.0"
        }
    )


def create_fallback_dossier(company: CompanyProfile) -> LeadDossier:
    """Create fallback dossier when processing fails"""
    
    fallback_score = LeadScore(
        company_id=company.company_id,
        score=40.0,
        why_now="Fallback dossier due to processing error",
        key_signals=["Processing error detected"],
        risk_factors=["System processing failure"],
        recommendation="Manual review required due to processing error"
    )
    
    fallback_fuel_inference = create_default_fuel_inference(company)
    
    return LeadDossier(
        company_id=company.company_id,
        company=company,
        products=["Diesel", "Petrol", "LPG"],
        score=fallback_score,
        signals=[],
        fuel_inference=fallback_fuel_inference,
        explanation="Fallback dossier created due to processing errors. Manual review recommended.",
        metadata={"fallback": True, "error": True}
    )


def create_default_fuel_inference(company: CompanyProfile) -> FuelInference:
    """Create default fuel inference for fallback cases"""
    
    default_products = {
        "Manufacturing": ["Diesel", "LPG", "Industrial Solvents"],
        "Logistics": ["Diesel", "Petrol", "Lubricants"],
        "Construction": ["Diesel", "Bitumen", "Lubricants"],
        "Technology": ["Diesel", "Petrol", "LPG"],
        "Retail": ["Diesel", "Petrol", "LPG"]
    }
    
    products = default_products.get(company.industry, ["Diesel", "Petrol", "LPG"])
    
    return FuelInference(
        company_id=company.company_id,
        top_products=products,
        confidence_scores=[0.6, 0.5, 0.4],
        reasoning=f"Default fuel inference for {company.industry} company",
        overall_confidence=0.5
    )


def generate_dossier_explanation(
    company: CompanyProfile,
    signals: List[Signal],
    fuel_inference: FuelInference,
    lead_score: LeadScore
) -> str:
    """Generate comprehensive explanation for the lead dossier"""
    
    explanation_parts = []
    
    # Company overview
    explanation_parts.append(f"Company Profile: {company.company_name}, operating in {company.industry} sector.")
    
    # Signal summary
    if signals:
        signal_types = list(set(s.signal_type for s in signals))
        high_conf_signals = [s for s in signals if s.confidence > 0.6]
        explanation_parts.append(
            f"Detected {len(signals)} business signals including {', '.join(signal_types)}. "
            f"{len(high_conf_signals)} signals have high confidence (>60%)."
        )
    else:
        explanation_parts.append("Limited business signals detected at this time.")
    
    # Fuel requirements
    if fuel_inference:
        explanation_parts.append(
            f"Primary fuel requirements identified: {', '.join(fuel_inference.top_products[:3])}. "
            f"Overall confidence in fuel demand assessment: {fuel_inference.overall_confidence:.1%}."
        )
        if fuel_inference.reasoning:
            explanation_parts.append(f"Fuel analysis reasoning: {fuel_inference.reasoning}")
    
    # Lead scoring
    explanation_parts.append(
        f"Lead Score: {lead_score.score:.1f}/100. {lead_score.why_now}"
    )
    
    # Key signals and risks
    if lead_score.key_signals:
        explanation_parts.append(f"Key positive indicators: {', '.join(lead_score.key_signals)}")
    
    if lead_score.risk_factors:
        explanation_parts.append(f"Risk factors: {', '.join(lead_score.risk_factors)}")
    
    # Recommendation
    explanation_parts.append(f"Recommendation: {lead_score.recommendation}")
    
    return " ".join(explanation_parts)
