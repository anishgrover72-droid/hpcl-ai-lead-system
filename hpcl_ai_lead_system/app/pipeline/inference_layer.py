import logging
from typing import List

from common.schemas import Signal, FuelInference, CompanyProfile

logger = logging.getLogger(__name__)


def combine_signals_and_fuel_behavior(
    company_profiles: List[CompanyProfile],
    signals: List[Signal], 
    fuel_inferences: List[FuelInference]
) -> List[FuelInference]:
    """
    Combine signals + fuel behavior
    Must return FuelInference for each company
    """
    try:
        combined_inferences = []
        
        for company in company_profiles:
            try:
                # Get company-specific data
                company_signals = [s for s in signals if s.company_id == company.company_id]
                fuel_inference = next((f for f in fuel_inferences if f.company_id == company.company_id), None)
                
                # Create combined inference
                if fuel_inference:
                    combined = enhance_fuel_inference(company, company_signals, fuel_inference)
                else:
                    combined = create_default_inference(company, company_signals)
                
                combined_inferences.append(combined)
                
            except Exception as e:
                logger.error(f"Error combining data for company {company.company_id}: {str(e)}")
                # Fallback inference
                fallback_inference = FuelInference(
                    company_id=company.company_id,
                    top_products=["Diesel", "Petrol", "LPG"],
                    confidence_scores=[0.6, 0.5, 0.4],
                    reasoning="Fallback combined inference due to processing error",
                    overall_confidence=0.4
                )
                combined_inferences.append(fallback_inference)
        
        logger.info(f"Successfully combined inferences for {len(combined_inferences)} companies")
        return combined_inferences
        
    except Exception as e:
        logger.error(f"Critical error in inference layer: {str(e)}")
        # Return minimal fallback
        fallback_inference = FuelInference(
            company_id="critical_fallback",
            top_products=["Diesel", "Petrol", "LPG"],
            confidence_scores=[0.6, 0.5, 0.4],
            reasoning="Critical fallback combined inference"
        )
        return [fallback_inference]


def enhance_fuel_inference(
    company: CompanyProfile, 
    signals: List[Signal], 
    fuel_inference: FuelInference
) -> FuelInference:
    """Enhance existing fuel inference with signal data"""
    
    # Analyze signal strength and types
    signal_types = list(set(s.signal_type for s in signals))
    high_confidence_signals = [s for s in signals if s.confidence > 0.7]
    
    # Adjust confidence based on signals
    signal_boost = len(high_confidence_signals) * 0.1
    adjusted_confidence = min(fuel_inference.overall_confidence + signal_boost, 1.0)
    
    # Enhance reasoning with signal insights
    signal_insights = []
    if "expansion" in signal_types:
        signal_insights.append("Company expansion indicates increased fuel demand")
    if "tender" in signal_types:
        signal_insights.append("Active tender participation suggests immediate fuel needs")
    if "investment" in signal_types:
        signal_insights.append("Investment activities signal long-term fuel requirements")
    
    enhanced_reasoning = fuel_inference.reasoning
    if signal_insights:
        enhanced_reasoning += "; " + "; ".join(signal_insights)
    
    # Adjust product rankings based on signals
    adjusted_products = adjust_products_by_signals(fuel_inference.top_products, signals)
    
    return FuelInference(
        company_id=company.company_id,
        top_products=adjusted_products,
        confidence_scores=fuel_inference.confidence_scores,
        reasoning=enhanced_reasoning,
        overall_confidence=adjusted_confidence,
        metadata={
            **fuel_inference.metadata,
            "signal_count": len(signals),
            "signal_types": signal_types,
            "enhancement_method": "signal_combination"
        }
    )


def create_default_inference(company: CompanyProfile, signals: List[Signal]) -> FuelInference:
    """Create default inference when no fuel inference exists"""
    
    # Default products based on industry
    if company.industry == "Logistics":
        default_products = ["Diesel", "Petrol", "Lubricants"]
    elif company.industry == "Manufacturing":
        default_products = ["Diesel", "LPG", "Industrial Solvents"]
    elif company.industry == "Construction":
        default_products = ["Diesel", "Bitumen", "Lubricants"]
    else:
        default_products = ["Diesel", "Petrol", "LPG"]
    
    default_confidence = 0.6
    if signals:
        # Boost confidence if signals exist
        signal_confidence = sum(s.confidence for s in signals) / len(signals)
        default_confidence = min(default_confidence + signal_confidence * 0.2, 1.0)
    
    reasoning = f"Default inference for {company.industry} company"
    if signals:
        reasoning += f"; based on {len(signals)} detected signals"
    
    return FuelInference(
        company_id=company.company_id,
        top_products=default_products,
        confidence_scores=[default_confidence] * 3,
        reasoning=reasoning,
        overall_confidence=default_confidence,
        metadata={
            "inference_type": "default",
            "signal_count": len(signals),
            "industry": company.industry
        }
    )


def adjust_products_by_signals(current_products: List[str], signals: List[Signal]) -> List[str]:
    """Adjust product rankings based on signal content"""
    
    # Product-signal mapping
    product_signal_boost = {
        "Diesel": ["expansion", "project", "investment"],
        "Petrol": ["expansion", "investment"],
        "LPG": ["expansion", "project"],
        "Lubricants": ["expansion", "project"],
        "Bitumen": ["project", "construction"]
    }
    
    # Calculate boost scores
    boost_scores = {}
    for product in current_products:
        boost_score = 0
        for signal in signals:
            if signal.signal_type in product_signal_boost.get(product, []):
                boost_score += signal.confidence
        boost_scores[product] = boost_score
    
    # Sort by boost score (keep original order for ties)
    boosted_products = sorted(
        current_products,
        key=lambda x: boost_scores.get(x, 0),
        reverse=True
    )
    
    return boosted_products
