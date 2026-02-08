import logging
from typing import List

from common.schemas import CleanDocument, CompanyProfile, Signal

logger = logging.getLogger(__name__)


def extract_signals(clean_documents: List[CleanDocument], company_profiles: List[CompanyProfile]) -> List[Signal]:
    """
    Always return at least one Signal per document
    Use keyword fallback if nothing found
    """
    try:
        signals = []
        
        for doc, company in zip(clean_documents, company_profiles):
            try:
                # Extract signals using keyword-based approach
                doc_signals = extract_signals_from_document(doc, company)
                signals.extend(doc_signals)
                
            except Exception as e:
                logger.error(f"Error extracting signals from document {doc.id}: {str(e)}")
                # Fallback signal
                fallback_signal = Signal(
                    signal_id=f"fallback_signal_{doc.id}",
                    document_id=doc.id,
                    company_id=company.company_id,
                    signal_type="fallback",
                    content="Fallback signal due to extraction error",
                    confidence=0.1
                )
                signals.append(fallback_signal)
        
        logger.info(f"Successfully extracted {len(signals)} signals")
        return signals
        
    except Exception as e:
        logger.error(f"Critical error in signal extraction: {str(e)}")
        # Return minimal fallback signal
        fallback_signal = Signal(
            signal_id="critical_fallback_signal",
            document_id="fallback_doc",
            company_id="fallback_company",
            signal_type="critical_fallback",
            content="Critical fallback signal"
        )
        return [fallback_signal]


def extract_signals_from_document(doc: CleanDocument, company: CompanyProfile) -> List[Signal]:
    """Extract signals from a single document"""
    signals = []
    content = doc.cleaned_content.lower()
    
    # Define signal patterns and keywords
    signal_patterns = {
        "expansion": ["expand", "expansion", "new facility", "growth", "scale"],
        "fuel_demand": ["fuel", "diesel", "petrol", "gas", "consumption", "supply"],
        "tender": ["tender", "bid", "contract", "procurement", "rfp"],
        "investment": ["invest", "investment", "funding", "capital", "budget"],
        "project": ["project", "initiative", "program", "development"]
    }
    
    signal_id_counter = 0
    
    for signal_type, keywords in signal_patterns.items():
        # Check if any keyword is present
        found_keywords = [kw for kw in keywords if kw in content]
        
        if found_keywords:
            # Extract relevant sentence/context
            context = extract_context(doc.cleaned_content, found_keywords[0])
            
            signal = Signal(
                signal_id=f"{doc.id}_signal_{signal_id_counter}",
                document_id=doc.id,
                company_id=company.company_id,
                signal_type=signal_type,
                content=context,
                confidence=len(found_keywords) / len(keywords),  # Simple confidence scoring
                metadata={
                    "keywords_found": found_keywords,
                    "source": "keyword_extraction"
                }
            )
            signals.append(signal)
            signal_id_counter += 1
    
    # If no signals found, create a generic signal
    if not signals:
        generic_signal = Signal(
            signal_id=f"{doc.id}_signal_generic",
            document_id=doc.id,
            company_id=company.company_id,
            signal_type="generic",
            content=f"Document contains business information about {company.company_name}",
            confidence=0.3,
            metadata={"fallback": True}
        )
        signals.append(generic_signal)
    
    return signals


def extract_context(content: str, keyword: str, window_size: int = 50) -> str:
    """Extract context around a keyword"""
    import re
    
    # Find keyword position
    pattern = re.compile(re.escape(keyword), re.IGNORECASE)
    match = pattern.search(content)
    
    if match:
        start = max(0, match.start() - window_size)
        end = min(len(content), match.end() + window_size)
        return content[start:end].strip()
    
    # Fallback: return first sentence
    sentences = content.split('.')
    return sentences[0].strip() if sentences else content[:100]
