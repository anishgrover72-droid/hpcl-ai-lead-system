import logging
import re
from typing import List

from common.schemas import RawDocument, CleanDocument

logger = logging.getLogger(__name__)


def preprocess_documents(raw_documents: List[RawDocument]) -> List[CleanDocument]:
    """
    Convert RawDocument → CleanDocument
    Ensure text field is never empty
    """
    try:
        clean_documents = []
        
        for raw_doc in raw_documents:
            try:
                # Basic text cleaning
                cleaned_content = clean_text(raw_doc.content)
                
                # Ensure content is never empty
                if not cleaned_content.strip():
                    cleaned_content = "No content available after processing."
                
                clean_doc = CleanDocument(
                    id=f"clean_{raw_doc.id}",
                    original_id=raw_doc.id,
                    title=clean_text(raw_doc.title),
                    content=raw_doc.content,
                    cleaned_content=cleaned_content,
                    language="en",  # TODO: Add language detection
                    metadata={
                        "original_source": raw_doc.source,
                        "original_url": raw_doc.url,
                        "processing_timestamp": raw_doc.timestamp
                    }
                )
                
                clean_documents.append(clean_doc)
                
            except Exception as e:
                logger.error(f"Error preprocessing document {raw_doc.id}: {str(e)}")
                # Create fallback clean document
                fallback_clean = CleanDocument(
                    id=f"clean_fallback_{raw_doc.id}",
                    original_id=raw_doc.id,
                    title="Fallback Title",
                    content=raw_doc.content,
                    cleaned_content="Content processing failed, using fallback."
                )
                clean_documents.append(fallback_clean)
        
        logger.info(f"Successfully preprocessed {len(clean_documents)} documents")
        return clean_documents
        
    except Exception as e:
        logger.error(f"Critical error in preprocessing layer: {str(e)}")
        # Return minimal fallback data
        fallback_clean = CleanDocument(
            id="clean_fallback_critical",
            original_id="critical_fallback",
            title="Critical Fallback",
            content="Critical fallback content.",
            cleaned_content="Critical fallback content after processing failure."
        )
        return [fallback_clean]


def clean_text(text: str) -> str:
    """Basic text cleaning operations"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.\,\!\?\-\:]', '', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text
