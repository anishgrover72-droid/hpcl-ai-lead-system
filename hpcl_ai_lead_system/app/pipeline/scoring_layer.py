import logging
from typing import List

from common.schemas import CompanyProfile, Signal, FuelInference, LeadScore

logger = logging.getLogger(__name__)


def score_leads(
    company_profiles: List[CompanyProfile],
    signals: List[Signal],
    fuel_inferences: List[FuelInference]
) -> List[LeadScore]:
    """
    Always return LeadScore between 0–100
    Add default "why_now" text if logic unavailable
    """
    try:
        lead_scores = []
        
        for company in company_profiles:
            try:
                # Get company-specific data
                company_signals = [s for s in signals if s.company_id == company.company_id]
                fuel_inference = next((f for f in fuel_inferences if f.company_id == company.company_id), None)
                
                # Calculate lead score
                score = calculate_lead_score(company, company_signals, fuel_inference)
                lead_scores.append(score)
                
            except Exception as e:
                logger.error(f"Error scoring lead for company {company.company_id}: {str(e)}")
                # Fallback score
                fallback_score = LeadScore(
                    company_id=company.company_id,
                    score=50.0,  # Neutral score
                    why_now="Fallback scoring due to processing error",
                    key_signals=["Error in processing"],
                    risk_factors=["Processing error"],
                    recommendation="Review manually due to processing error"
                )
                lead_scores.append(fallback_score)
        
        logger.info(f"Successfully scored {len(lead_scores)} leads")
        return lead_scores
        
    except Exception as e:
        logger.error(f"Critical error in scoring layer: {str(e)}")
        # Return minimal fallback
        fallback_score = LeadScore(
            company_id="critical_fallback",
            score=30.0,
            why_now="Critical fallback scoring",
            key_signals=["System error"],
            risk_factors=["Critical processing error"],
            recommendation="Immediate manual review required"
        )
        return [fallback_score]


def calculate_lead_score(
    company: CompanyProfile,
    signals: List[Signal],
    fuel_inference: FuelInference
) -> LeadScore:
    """Calculate lead score for a single company"""
    
    # Base score components
    industry_score = get_industry_score(company.industry)
    signal_score = calculate_signal_score(signals)
    fuel_score = calculate_fuel_score(fuel_inference)
    
    # Combine scores with weights
    total_score = (
        industry_score * 0.3 +
        signal_score * 0.4 +
        fuel_score * 0.3
    )
    
    # Ensure score is within 0-100 range
    total_score = max(0, min(100, total_score))
    
    # Generate insights
    key_signals = extract_key_signals(signals)
    risk_factors = identify_risk_factors(company, signals)
    why_now = generate_why_now(company, signals, fuel_inference)
    recommendation = generate_recommendation(total_score, key_signals, risk_factors)
    
    return LeadScore(
        company_id=company.company_id,
        score=total_score,
        why_now=why_now,
        key_signals=key_signals,
        risk_factors=risk_factors,
        recommendation=recommendation,
        metadata={
            "industry": company.industry,
            "signal_count": len(signals),
            "fuel_confidence": fuel_inference.overall_confidence if fuel_inference else 0,
            "score_breakdown": {
                "industry": industry_score,
                "signals": signal_score,
                "fuel": fuel_score
            }
        }
    )


def get_industry_score(industry: str) -> float:
    """Get base score based on industry"""
    industry_scores = {
        "Manufacturing": 75,
        "Logistics": 85,
        "Construction": 80,
        "Technology": 60,
        "Retail": 70
    }
    return industry_scores.get(industry, 50)


def calculate_signal_score(signals: List[Signal]) -> float:
    """Calculate score based on signals"""
    if not signals:
        return 30  # Base score for no signals
    
    # Signal type weights
    signal_weights = {
        "tender": 90,
        "expansion": 85,
        "investment": 80,
        "project": 75,
        "fuel_demand": 70,
        "generic": 40
    }
    
    # Weighted average of signal scores
    total_weighted_score = 0
    total_weight = 0
    
    for signal in signals:
        weight = signal_weights.get(signal.signal_type, 50)
        confidence_adjusted_score = weight * signal.confidence
        total_weighted_score += confidence_adjusted_score
        total_weight += weight
    
    if total_weight == 0:
        return 30
    
    return (total_weighted_score / total_weight) * 100


def calculate_fuel_score(fuel_inference: FuelInference) -> float:
    """Calculate score based on fuel inference"""
    if not fuel_inference:
        return 30
    
    # Base score from overall confidence
    base_score = fuel_inference.overall_confidence * 100
    
    # Boost for high-demand products
    high_demand_products = ["Diesel", "Petrol", "LPG"]
    high_demand_count = sum(1 for product in fuel_inference.top_products if product in high_demand_products)
    demand_boost = high_demand_count * 5
    
    return min(100, base_score + demand_boost)


def extract_key_signals(signals: List[Signal]) -> List[str]:
    """Extract key signals for lead scoring"""
    if not signals:
        return ["No specific signals detected"]
    
    # Get high-confidence signals
    high_conf_signals = [s for s in signals if s.confidence > 0.6]
    
    if high_conf_signals:
        return [f"{s.signal_type.title()} activity detected" for s in high_conf_signals[:3]]
    else:
        return [f"{signals[0].signal_type.title()} activity detected"]


def identify_risk_factors(company: CompanyProfile, signals: List[Signal]) -> List[str]:
    """Identify potential risk factors"""
    risk_factors = []
    
    # Industry risks
    if company.industry == "Unknown":
        risk_factors.append("Unidentified industry sector")
    
    # Signal risks
    if not signals:
        risk_factors.append("Limited activity signals")
    elif len(signals) == 1:
        risk_factors.append("Single source of information")
    
    # Confidence risks
    low_confidence_signals = [s for s in signals if s.confidence < 0.4]
    if low_confidence_signals:
        risk_factors.append("Low confidence in detected signals")
    
    return risk_factors if risk_factors else ["Standard market risks"]


def generate_why_now(company: CompanyProfile, signals: List[Signal], fuel_inference: FuelInference) -> str:
    """Generate why now explanation"""
    reasons = []
    
    # Signal-based reasons
    signal_types = list(set(s.signal_type for s in signals))
    if "tender" in signal_types:
        reasons.append("Active tender participation indicates immediate fuel requirements")
    elif "expansion" in signal_types:
        reasons.append("Company expansion suggests upcoming increased fuel demand")
    elif "investment" in signal_types:
        reasons.append("Recent investment activities signal growing operational needs")
    
    # Fuel-based reasons
    if fuel_inference and fuel_inference.overall_confidence > 0.7:
        reasons.append(f"High confidence in demand for {', '.join(fuel_inference.top_products[:2])}")
    
    # Default reason
    if not reasons:
        reasons.append("Business activity indicates potential fuel requirements")
    
    return "; ".join(reasons)


def generate_recommendation(score: float, key_signals: List[str], risk_factors: List[str]) -> str:
    """Generate recommendation based on score and factors"""
    if score >= 80:
        return "High priority - Immediate outreach recommended"
    elif score >= 60:
        return "Medium priority - Schedule follow-up within week"
    elif score >= 40:
        return "Low priority - Monitor for additional signals"
    else:
        return "Very low priority - Requires significant additional signals"
