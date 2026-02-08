import logging
from typing import List

from common.schemas import CompanyProfile, Signal, FuelInference

logger = logging.getLogger(__name__)

# HPCL product catalog
HPCL_PRODUCTS = [
    "Diesel", "Petrol", "LPG", "Aviation Turbine Fuel", "Bitumen",
    "Lubricants", "Greases", "Specialty Solvents", "Marine Fuel",
    "Industrial Solvents", "Kerosene", "CNG", "PNG"
]


def infer_fuel_behavior(company_profiles: List[CompanyProfile], signals: List[Signal]) -> List[FuelInference]:
    """
    Always return top 3 HPCL products
    Confidence = default 0.6 if uncertain
    """
    try:
        fuel_inferences = []
        
        for company in company_profiles:
            try:
                # Get company-specific signals
                company_signals = [s for s in signals if s.company_id == company.company_id]
                
                # Infer fuel behavior
                inference = infer_for_company(company, company_signals)
                fuel_inferences.append(inference)
                
            except Exception as e:
                logger.error(f"Error inferring fuel behavior for company {company.company_id}: {str(e)}")
                # Fallback inference
                fallback_inference = FuelInference(
                    company_id=company.company_id,
                    top_products=["Diesel", "Petrol", "LPG"],
                    confidence_scores=[0.6, 0.5, 0.4],
                    reasoning="Fallback inference due to processing error",
                    overall_confidence=0.4
                )
                fuel_inferences.append(fallback_inference)
        
        logger.info(f"Successfully generated fuel inferences for {len(fuel_inferences)} companies")
        return fuel_inferences
        
    except Exception as e:
        logger.error(f"Critical error in fuel behavior inference: {str(e)}")
        # Return minimal fallback
        fallback_inference = FuelInference(
            company_id="critical_fallback",
            top_products=["Diesel", "Petrol", "LPG"],
            confidence_scores=[0.6, 0.5, 0.4],
            reasoning="Critical fallback inference"
        )
        return [fallback_inference]


def infer_for_company(company: CompanyProfile, signals: List[Signal]) -> FuelInference:
    """Infer fuel behavior for a single company"""
    
    # Product scoring based on industry and signals
    product_scores = {product: 0.0 for product in HPCL_PRODUCTS}
    
    # Industry-based scoring
    industry_scores = get_industry_product_scores(company.industry)
    for product, score in industry_scores.items():
        product_scores[product] += score
    
    # Signal-based scoring
    for signal in signals:
        signal_scores = get_signal_product_scores(signal.signal_type, signal.content)
        for product, score in signal_scores.items():
            product_scores[product] += score * signal.confidence
    
    # Get top 3 products
    sorted_products = sorted(product_scores.items(), key=lambda x: x[1], reverse=True)[:3]
    top_products = [product for product, score in sorted_products]
    confidence_scores = [min(score / 2.0, 1.0) for product, score in sorted_products]  # Normalize to 0-1
    
    # Generate reasoning
    reasoning = generate_reasoning(company, signals, top_products)
    
    # Calculate overall confidence
    overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.6
    overall_confidence = max(overall_confidence, 0.6)  # Ensure minimum confidence
    
    return FuelInference(
        company_id=company.company_id,
        top_products=top_products,
        confidence_scores=confidence_scores,
        reasoning=reasoning,
        overall_confidence=overall_confidence,
        metadata={
            "industry": company.industry,
            "signal_count": len(signals),
            "scoring_method": "rule_based"
        }
    )


def get_industry_product_scores(industry: str) -> dict:
    """Get product scores based on industry"""
    industry_mapping = {
        "Manufacturing": {
            "Diesel": 0.8, "LPG": 0.7, "Industrial Solvents": 0.6,
            "Lubricants": 0.5, "Petrol": 0.3
        },
        "Logistics": {
            "Diesel": 0.9, "Petrol": 0.8, "Lubricants": 0.6,
            "Greases": 0.4, "CNG": 0.3
        },
        "Construction": {
            "Diesel": 0.9, "Bitumen": 0.8, "Lubricants": 0.5,
            "Industrial Solvents": 0.4, "Petrol": 0.3
        },
        "Technology": {
            "Diesel": 0.4, "Petrol": 0.3, "LPG": 0.3,
            "Specialty Solvents": 0.2
        },
        "Retail": {
            "Diesel": 0.6, "Petrol": 0.7, "LPG": 0.5,
            "Lubricants": 0.4, "CNG": 0.3
        }
    }
    
    return industry_mapping.get(industry, {
        "Diesel": 0.6, "Petrol": 0.5, "LPG": 0.4
    })


def get_signal_product_scores(signal_type: str, content: str) -> dict:
    """Get product scores based on signal content"""
    scores = {}
    content_lower = content.lower()
    
    # Keyword-based product scoring
    product_keywords = {
        "Diesel": ["diesel", "truck", "heavy", "generator"],
        "Petrol": ["petrol", "gasoline", "car", "vehicle"],
        "LPG": ["lpg", "cooking", "gas", "cylinder"],
        "Lubricants": ["lubricant", "oil", "grease", "machinery"],
        "Bitumen": ["bitumen", "asphalt", "road", "construction"],
        "Aviation Turbine Fuel": ["aviation", "aircraft", "jet", "plane"],
        "Marine Fuel": ["marine", "ship", "boat", "sea"]
    }
    
    for product, keywords in product_keywords.items():
        score = sum(1 for keyword in keywords if keyword in content_lower)
        scores[product] = score * 0.2  # Weight by 0.2 per keyword match
    
    return scores


def generate_reasoning(company: CompanyProfile, signals: List[Signal], top_products: List[str]) -> str:
    """Generate reasoning for fuel inference"""
    reasoning_parts = []
    
    # Industry reasoning
    if company.industry != "Unknown":
        reasoning_parts.append(f"Company in {company.industry} sector typically uses {', '.join(top_products[:2])}")
    
    # Signal reasoning
    if signals:
        signal_types = list(set(s.signal_type for s in signals))
        reasoning_parts.append(f"Detected {', '.join(signal_types)} activities indicating fuel demand")
    
    # Product reasoning
    reasoning_parts.append(f"Top fuel products identified: {', '.join(top_products)}")
    
    return "; ".join(reasoning_parts) if reasoning_parts else "Generic fuel behavior inference based on standard business patterns"
