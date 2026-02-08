#!/usr/bin/env python3
"""
HPCL AI Lead System - Web Server
Simple Flask server to run pipeline on localhost
"""

import sys
import os
import json
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string

# Add the app directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import pipeline functions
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

app = Flask(__name__)

# HTML Template for Dashboard
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>HPCL AI Lead System</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #e74c3c; text-align: center; margin-bottom: 30px; }
        .status { padding: 15px; margin: 20px 0; border-radius: 5px; }
        .success { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .info { background-color: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }
        .btn { background-color: #e74c3c; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin: 10px 5px; }
        .btn:hover { background-color: #c0392b; }
        .results { margin-top: 30px; }
        .dossier { border: 1px solid #ddd; padding: 20px; margin: 15px 0; border-radius: 8px; background-color: #fafafa; }
        .score { font-size: 24px; font-weight: bold; color: #27ae60; }
        .company { font-size: 18px; font-weight: bold; color: #2c3e50; margin: 10px 0; }
        .products { color: #7f8c8d; margin: 5px 0; }
        .officer { color: #8e44ad; font-style: italic; }
        .loading { text-align: center; margin: 20px 0; }
        .summary { background-color: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔥 HPCL AI Lead Intelligence System</h1>
        
        <div class="status info">
            <strong>System Status:</strong> Ready to process leads and generate intelligence
        </div>
        
        <div style="text-align: center;">
            <button class="btn" onclick="runPipeline()">🚀 Run Pipeline</button>
            <button class="btn" onclick="window.location.reload()">🔄 Refresh</button>
        </div>
        
        <div id="loading" class="loading" style="display: none;">
            <h3>⏳ Processing Pipeline...</h3>
            <p>Please wait while we analyze documents and generate leads...</p>
        </div>
        
        <div id="results" class="results"></div>
    </div>

    <script>
        function runPipeline() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').innerHTML = '';
            
            fetch('/run-pipeline', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('loading').style.display = 'none';
                displayResults(data);
            })
            .catch(error => {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('results').innerHTML = 
                    '<div class="status error">Error: ' + error.message + '</div>';
            });
        }
        
        function displayResults(data) {
            let html = '';
            
            // Summary
            html += '<div class="summary">';
            html += '<h3>📊 Pipeline Execution Summary</h3>';
            html += '<p><strong>Total Documents:</strong> ' + data.summary.total_documents + '</p>';
            html += '<p><strong>Companies Identified:</strong> ' + data.summary.companies_identified + '</p>';
            html += '<p><strong>Signals Extracted:</strong> ' + data.summary.signals_extracted + '</p>';
            html += '<p><strong>Qualified Leads:</strong> ' + data.summary.qualified_leads + '</p>';
            html += '<p><strong>Execution Time:</strong> ' + data.summary.execution_time + 's</p>';
            html += '</div>';
            
            // Lead Dossiers
            html += '<h3>📋 Generated Lead Dossiers</h3>';
            data.dossiers.forEach(dossier => {
                html += '<div class="dossier">';
                html += '<div class="company">' + dossier.company_name + '</div>';
                html += '<div class="score">Score: ' + dossier.score + '/100</div>';
                html += '<div class="products">Industry: ' + dossier.industry + '</div>';
                html += '<div class="products">Products: ' + dossier.products.join(', ') + '</div>';
                html += '<div class="officer">Sales Officer: ' + dossier.sales_officer + '</div>';
                html += '<p><strong>Why Now:</strong> ' + dossier.why_now + '</p>';
                html += '<p><strong>Recommendation:</strong> ' + dossier.recommendation + '</p>';
                html += '</div>';
            });
            
            document.getElementById('results').innerHTML = html;
        }
    </script>
</body>
</html>
"""


@app.route('/')
def dashboard():
    """Main dashboard"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/run-pipeline', methods=['POST'])
def run_pipeline():
    """Execute the complete pipeline"""
    try:
        start_time = datetime.now()
        
        # Execute pipeline
        raw_documents = ingest_documents()
        clean_documents = preprocess_documents(raw_documents)
        company_profiles = resolve_companies(clean_documents)
        signals = extract_signals(clean_documents, company_profiles)
        fuel_inferences = infer_fuel_behavior(company_profiles, signals)
        combined_inferences = combine_signals_and_fuel_behavior(
            company_profiles, signals, fuel_inferences
        )
        lead_scores = score_leads(company_profiles, signals, combined_inferences)
        filtered_companies, filtered_signals, filtered_scores = filter_negative_signals(
            company_profiles, signals, lead_scores
        )
        dossiers = create_lead_dossiers(
            filtered_companies, filtered_signals, combined_inferences, filtered_scores
        )
        assigned_dossiers = assign_sales_officers(dossiers)
        notifications = create_notifications(assigned_dossiers)
        
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        # Format response
        response_dossiers = []
        for dossier in assigned_dossiers:
            response_dossiers.append({
                'company_name': dossier.company.company_name,
                'industry': dossier.company.industry,
                'score': round(dossier.score.score, 1),
                'products': dossier.products,
                'sales_officer': dossier.metadata.get('assigned_sales_officer', 'Unassigned') if dossier.metadata else 'Unassigned',
                'why_now': dossier.score.why_now,
                'recommendation': dossier.score.recommendation
            })
        
        return jsonify({
            'success': True,
            'summary': {
                'total_documents': len(raw_documents),
                'companies_identified': len(company_profiles),
                'signals_extracted': len(signals),
                'qualified_leads': len(filtered_companies),
                'execution_time': round(execution_time, 2)
            },
            'dossiers': response_dossiers,
            'timestamp': end_time.isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })


@app.route('/api/pipeline-status')
def pipeline_status():
    """Get pipeline status"""
    return jsonify({
        'status': 'ready',
        'layers': [
            'ingestion', 'preprocessing', 'entity_resolution',
            'signal_extraction', 'fuel_behavior', 'inference',
            'scoring', 'negative_signal_filtering', 'lead_dossier',
            'routing', 'notification'
        ]
    })


if __name__ == '__main__':
    print("🌐 Starting HPCL AI Lead System Web Server")
    print("📊 Dashboard will be available at: http://localhost:8080")
    print("🔧 API Health Check: http://localhost:8080/health")
    print("🚀 Pipeline Execution: POST http://localhost:8080/run-pipeline")
    print("\n" + "="*60)
    print("Press Ctrl+C to stop the server")
    print("="*60)
    
    app.run(host='0.0.0.0', port=8080, debug=True)
