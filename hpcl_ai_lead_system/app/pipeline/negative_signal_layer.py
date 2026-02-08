import logging
from typing import List

from common.schemas import CompanyProfile, Signal, LeadScore

logger = logging.getLogger(__name__)


def filter_negative_signals(
    company_profiles: List[CompanyProfile],
    signals: List[Signal],
    lead_scores: List[LeadScore]
) -> tuple[List[CompanyProfile], List[Signal], List[LeadScore]]:
    """
    If no negative signals → pass-through
    Never block pipeline execution
    """
    try:
        # Identify negative signals
        negative_signals = identify_negative_signals(signals)
        
        if not negative_signals:
            logger.info("No negative signals detected - passing through all data")
            return company_profiles, signals, lead_scores
        
        # Filter out companies with strong negative signals
        filtered_companies = []
        filtered_signals = []
        filtered_scores = []
        
        negative_company_ids = set(s.company_id for s in negative_signals if s.confidence > 0.7)
        
        for company in company_profiles:
            if company.company_id not in negative_company_ids:
                filtered_companies.append(company)
                
                # Add corresponding signals and scores
                company_signals = [s for s in signals if s.company_id == company.company_id]
                filtered_signals.extend(company_signals)
                
                company_score = next((s for s in lead_scores if s.company_id == company.company_id), None)
                if company_score:
                    filtered_scores.append(company_score)
            else:
                logger.info(f"Filtering out company {company.company_id} due to negative signals")
        
        logger.info(f"Filtered {len(company_profiles) - len(filtered_companies)} companies with negative signals")
        return filtered_companies, filtered_signals, filtered_scores
        
    except Exception as e:
        logger.error(f"Error in negative signal filtering: {str(e)}")
        # On error, pass through all data to avoid blocking pipeline
        logger.warning("Passing through all data due to processing error")
        return company_profiles, signals, lead_scores


def identify_negative_signals(signals: List[Signal]) -> List[Signal]:
    """Identify potentially negative business signals"""
    
    negative_keywords = {
        "bankruptcy": ["bankruptcy", "insolvent", "liquidation", "bankrupt"],
        "financial_trouble": ["loss", "debt", "financial crisis", "cash flow", "default"],
        "legal_issues": ["lawsuit", "legal action", "court case", "investigation"],
        "shutdown": ["shutdown", "closure", "closed", "ceased operations"],
        "market_decline": ["decline", "downturn", "recession", "market loss"]
    }
    
    negative_signals = []
    
    for signal in signals:
        content_lower = signal.content.lower()
        
        # Check for negative keywords
        for negative_type, keywords in negative_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                # Create negative signal
                negative_signal = Signal(
                    signal_id=f"negative_{signal.signal_id}",
                    document_id=signal.document_id,
                    company_id=signal.company_id,
                    signal_type=f"negative_{negative_type}",
                    content=f"Negative indicator detected: {signal.content}",
                    confidence=signal.confidence * 0.8,  # Slightly reduce confidence
                    metadata={
                        "original_signal": signal.signal_id,
                        "negative_type": negative_type,
                        "keywords_found": [kw for kw in keywords if kw in content_lower]
                    }
                )
                negative_signals.append(negative_signal)
                break  # Only mark as negative once per signal
    
    return negative_signals


def assess_negative_impact(negative_signals: List[Signal]) -> dict:
    """Assess the impact of negative signals"""
    
    if not negative_signals:
        return {"impact_level": "none", "reasoning": "No negative signals detected"}
    
    # Count by negative type
    negative_counts = {}
    total_confidence = 0
    
    for signal in negative_signals:
        signal_type = signal.signal_type
        negative_counts[signal_type] = negative_counts.get(signal_type, 0) + 1
        total_confidence += signal.confidence
    
    # Determine impact level
    avg_confidence = total_confidence / len(negative_signals) if negative_signals else 0
    
    if avg_confidence > 0.8 or len(negative_signals) >= 3:
        impact_level = "high"
    elif avg_confidence > 0.6 or len(negative_signals) >= 2:
        impact_level = "medium"
    else:
        impact_level = "low"
    
    reasoning = f"Detected {len(negative_signals)} negative signals with average confidence {avg_confidence:.2f}"
    
    return {
        "impact_level": impact_level,
        "reasoning": reasoning,
        "negative_counts": negative_counts,
        "average_confidence": avg_confidence
    }
