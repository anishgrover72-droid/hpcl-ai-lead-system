#!/usr/bin/env python3
"""
HPCL AI Lead System - Pipeline Runner
Executes the complete lead generation pipeline end-to-end
"""

import logging
import sys
import os
from datetime import datetime

# Add the app directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import all pipeline layers
from pipeline.ingestion_layer import ingest_documents
from pipeline.preprocessing_layer import preprocess_documents
from pipeline.entity_resolution_layer import resolve_companies
from pipeline.signal_extraction_layer import extract_signals
from pipeline.fuel_behavior_layer import infer_fuel_behavior
from pipeline.inference_layer import combine_signals_and_fuel_behavior
from pipeline.scoring_layer import score_leads
from pipeline.negative_signal_layer import filter_negative_signals
from pipeline.lead_dossier_layer import create_lead_dossiers
from pipeline.routing_layer import assign_sales_officers
from pipeline.notification_layer import create_notifications

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('pipeline_execution.log')
    ]
)

logger = logging.getLogger(__name__)


def main():
    """
    Main pipeline execution function
    1. Load config (simplified for now)
    2. Call ingestion
    3. Sequentially pass outputs through all layers
    4. Print final Lead Dossier
    5. Print notification payload
    6. Exit cleanly
    """
    
    print("🚀 Starting HPCL AI Lead System Pipeline")
    print("=" * 60)
    
    try:
        # Step 1: Ingestion
        print("\n📥 STEP 1: Document Ingestion")
        raw_documents = ingest_documents()
        print(f"✅ Ingested {len(raw_documents)} raw documents")
        
        # Step 2: Preprocessing
        print("\n🧹 STEP 2: Document Preprocessing")
        clean_documents = preprocess_documents(raw_documents)
        print(f"✅ Preprocessed {len(clean_documents)} documents")
        
        # Step 3: Entity Resolution
        print("\n🏢 STEP 3: Entity Resolution")
        company_profiles = resolve_companies(clean_documents)
        print(f"✅ Resolved {len(company_profiles)} company profiles")
        
        # Step 4: Signal Extraction
        print("\n📡 STEP 4: Signal Extraction")
        signals = extract_signals(clean_documents, company_profiles)
        print(f"✅ Extracted {len(signals)} signals")
        
        # Step 5: Fuel Behavior Inference
        print("\n⛽ STEP 5: Fuel Behavior Inference")
        fuel_inferences = infer_fuel_behavior(company_profiles, signals)
        print(f"✅ Generated {len(fuel_inferences)} fuel inferences")
        
        # Step 6: Combined Inference
        print("\n🧠 STEP 6: Combined Inference")
        combined_inferences = combine_signals_and_fuel_behavior(
            company_profiles, signals, fuel_inferences
        )
        print(f"✅ Combined inferences for {len(combined_inferences)} companies")
        
        # Step 7: Lead Scoring
        print("\n📊 STEP 7: Lead Scoring")
        lead_scores = score_leads(company_profiles, signals, combined_inferences)
        print(f"✅ Scored {len(lead_scores)} leads")
        
        # Step 8: Negative Signal Filtering
        print("\n🚫 STEP 8: Negative Signal Filtering")
        filtered_companies, filtered_signals, filtered_scores = filter_negative_signals(
            company_profiles, signals, lead_scores
        )
        print(f"✅ Filtered to {len(filtered_companies)} qualified companies")
        
        # Step 9: Lead Dossier Creation
        print("\n📁 STEP 9: Lead Dossier Creation")
        dossiers = create_lead_dossiers(
            filtered_companies, filtered_signals, combined_inferences, filtered_scores
        )
        print(f"✅ Created {len(dossiers)} lead dossiers")
        
        # Step 10: Sales Officer Assignment
        print("\n👥 STEP 10: Sales Officer Assignment")
        assigned_dossiers = assign_sales_officers(dossiers)
        print(f"✅ Assigned sales officers to {len(assigned_dossiers)} dossiers")
        
        # Step 11: Notifications
        print("\n📢 STEP 11: Notification Generation")
        notifications = create_notifications(assigned_dossiers)
        print(f"✅ Generated {len(notifications)} notifications")
        
        # Print Summary
        print("\n" + "="*60)
        print("📈 PIPELINE EXECUTION SUMMARY")
        print("="*60)
        print(f"Total Documents Processed: {len(raw_documents)}")
        print(f"Companies Identified: {len(company_profiles)}")
        print(f"Signals Extracted: {len(signals)}")
        print(f"Qualified Leads: {len(filtered_companies)}")
        print(f"Final Dossiers: {len(dossiers)}")
        print(f"Notifications Sent: {len(notifications)}")
        
        # Show sample dossier
        if dossiers:
            print("\n" + "="*60)
            print("📋 SAMPLE LEAD DOSSIER")
            print("="*60)
            sample_dossier = dossiers[0]
            print(f"Company: {sample_dossier.company.company_name}")
            print(f"Industry: {sample_dossier.company.industry}")
            print(f"Score: {sample_dossier.score.score:.1f}/100")
            print(f"Products: {', '.join(sample_dossier.products)}")
            print(f"Sales Officer: {sample_dossier.metadata.get('assigned_sales_officer', 'Unassigned')}")
            print(f"\nExplanation: {sample_dossier.explanation}")
        
        print("\n🎉 Pipeline completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}")
        print(f"\n❌ Pipeline failed with error: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
