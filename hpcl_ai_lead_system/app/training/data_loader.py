import pandas as pd
import json
import logging
from typing import Dict, List, Tuple, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class TrainingDataLoader:
    """Load and prepare training data for ML models"""
    
    def __init__(self, data_dir: str = "training/data"):
        self.data_dir = Path(data_dir)
        self.data = None
        
    def load_csv_data(self, filename: str) -> pd.DataFrame:
        """Load training data from CSV file"""
        try:
            file_path = self.data_dir / filename
            df = pd.read_csv(file_path)
            logger.info(f"Loaded {len(df)} records from {filename}")
            return df
        except Exception as e:
            logger.error(f"Error loading CSV {filename}: {str(e)}")
            raise
    
    def load_json_data(self, filename: str) -> List[Dict]:
        """Load training data from JSON file"""
        try:
            file_path = self.data_dir / filename
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded {len(data)} records from {filename}")
            return data
        except Exception as e:
            logger.error(f"Error loading JSON {filename}: {str(e)}")
            raise
    
    def load_excel_data(self, filename: str, sheet_name: str = None) -> pd.DataFrame:
        """Load training data from Excel file"""
        try:
            file_path = self.data_dir / filename
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            logger.info(f"Loaded {len(df)} records from {filename}")
            return df
        except Exception as e:
            logger.error(f"Error loading Excel {filename}: {str(e)}")
            raise
    
    def prepare_lead_scoring_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare data for lead scoring model
        Returns features (X) and target (y)
        """
        try:
            # Expected columns in your dataset:
            # - text_content: document/company description
            # - industry: company industry
            # - company_size: company size (small/medium/large)
            # - location: company location
            # - signal_types: list of detected signals
            # - fuel_products: list of fuel products
            # - lead_score: target variable (0-100)
            
            # Feature engineering
            features = pd.DataFrame()
            
            # Text features
            if 'text_content' in df.columns:
                features['text_length'] = df['text_content'].str.len()
                features['word_count'] = df['text_content'].str.split().str.len()
            
            # Industry encoding
            if 'industry' in df.columns:
                features = pd.concat([features, pd.get_dummies(df['industry'], prefix='industry')], axis=1)
            
            # Company size encoding
            if 'company_size' in df.columns:
                size_mapping = {'small': 1, 'medium': 2, 'large': 3}
                features['company_size_numeric'] = df['company_size'].map(size_mapping).fillna(2)
            
            # Signal count
            if 'signal_types' in df.columns:
                features['signal_count'] = df['signal_types'].apply(lambda x: len(x) if isinstance(x, list) else 0)
            
            # Fuel product count
            if 'fuel_products' in df.columns:
                features['product_count'] = df['fuel_products'].apply(lambda x: len(x) if isinstance(x, list) else 0)
            
            # Target variable
            if 'lead_score' in df.columns:
                target = df['lead_score']
            else:
                raise ValueError("Target column 'lead_score' not found in dataset")
            
            # Fill missing values
            features = features.fillna(0)
            
            logger.info(f"Prepared features: {features.shape[1]} columns, {len(features)} samples")
            return features, target
            
        except Exception as e:
            logger.error(f"Error preparing lead scoring data: {str(e)}")
            raise
    
    def prepare_signal_classification_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare data for signal classification model
        Returns features (X) and target (y)
        """
        try:
            # Expected columns:
            # - text_content: text to classify
            # - signal_type: target variable (expansion, tender, investment, etc.)
            
            features = pd.DataFrame()
            
            # Text features
            if 'text_content' in df.columns:
                features['text_length'] = df['text_content'].str.len()
                features['word_count'] = df['text_content'].str.split().str.len()
                features['avg_word_length'] = df['text_content'].apply(lambda x: sum(len(word) for word in str(x).split()) / len(str(x).split()) if len(str(x).split()) > 0 else 0)
            
            # Target variable
            if 'signal_type' in df.columns:
                target = df['signal_type']
            else:
                raise ValueError("Target column 'signal_type' not found in dataset")
            
            # Fill missing values
            features = features.fillna(0)
            
            logger.info(f"Prepared signal classification data: {features.shape[1]} features, {len(features)} samples")
            return features, target
            
        except Exception as e:
            logger.error(f"Error preparing signal classification data: {str(e)}")
            raise
    
    def prepare_fuel_demand_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Prepare data for fuel demand prediction model
        Returns features (X) and multi-target (y) for different fuel products
        """
        try:
            # Expected columns:
            # - text_content: company/document text
            # - industry: company industry
            # - company_size: company size
            # - diesel_demand: target (0-1 or 0-100)
            # - petrol_demand: target
            # - lpg_demand: target
            # - etc. for other fuel products
            
            features = pd.DataFrame()
            
            # Text features
            if 'text_content' in df.columns:
                features['text_length'] = df['text_content'].str.len()
                features['word_count'] = df['text_content'].str.split().str.len()
            
            # Industry encoding
            if 'industry' in df.columns:
                features = pd.concat([features, pd.get_dummies(df['industry'], prefix='industry')], axis=1)
            
            # Company size encoding
            if 'company_size' in df.columns:
                size_mapping = {'small': 1, 'medium': 2, 'large': 3}
                features['company_size_numeric'] = df['company_size'].map(size_mapping).fillna(2)
            
            # Target variables (fuel demand predictions)
            fuel_products = ['diesel_demand', 'petrol_demand', 'lpg_demand', 'lubricants_demand', 'bitumen_demand']
            targets = pd.DataFrame()
            
            for product in fuel_products:
                if product in df.columns:
                    targets[product] = df[product]
            
            if targets.empty:
                raise ValueError("No fuel demand target columns found. Expected columns like 'diesel_demand', 'petrol_demand', etc.")
            
            # Fill missing values
            features = features.fillna(0)
            targets = targets.fillna(0)
            
            logger.info(f"Prepared fuel demand data: {features.shape[1]} features, {len(features)} samples, {targets.shape[1]} targets")
            return features, targets
            
        except Exception as e:
            logger.error(f"Error preparing fuel demand data: {str(e)}")
            raise
    
    def validate_data_schema(self, df: pd.DataFrame, task_type: str) -> bool:
        """Validate that dataset has required columns for the task"""
        
        required_columns = {
            'lead_scoring': ['text_content', 'lead_score'],
            'signal_classification': ['text_content', 'signal_type'],
            'fuel_demand': ['text_content']
        }
        
        if task_type not in required_columns:
            raise ValueError(f"Unknown task type: {task_type}")
        
        missing_cols = set(required_columns[task_type]) - set(df.columns)
        if missing_cols:
            logger.warning(f"Missing recommended columns for {task_type}: {missing_cols}")
            return False
        
        return True
    
    def get_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get summary statistics of the dataset"""
        return {
            'shape': df.shape,
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict(),
            'null_counts': df.isnull().sum().to_dict(),
            'sample_data': df.head().to_dict()
        }
