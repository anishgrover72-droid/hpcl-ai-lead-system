import pandas as pd
import numpy as np
import joblib
import logging
from typing import Dict, Any, Tuple, Optional
from pathlib import Path
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.svm import SVR, SVC
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Train ML models for different tasks in the lead intelligence system"""
    
    def __init__(self, model_dir: str = "training/models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        self.scalers = {}
        self.encoders = {}
        self.vectorizers = {}
        
    def train_lead_scoring_model(self, X: pd.DataFrame, y: pd.Series, model_type: str = "random_forest") -> Dict[str, Any]:
        """Train lead scoring regression model"""
        try:
            logger.info(f"Training lead scoring model with {model_type}")
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Select model
            if model_type == "random_forest":
                model = RandomForestRegressor(n_estimators=100, random_state=42)
            elif model_type == "linear_regression":
                model = LinearRegression()
            elif model_type == "svr":
                model = SVR()
            else:
                raise ValueError(f"Unknown model type: {model_type}")
            
            # Train model
            model.fit(X_train_scaled, y_train)
            
            # Predictions
            y_pred = model.predict(X_test_scaled)
            
            # Evaluation
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
            
            # Save model and scaler
            model_path = self.model_dir / "lead_scoring_model.pkl"
            scaler_path = self.model_dir / "lead_scoring_scaler.pkl"
            
            joblib.dump(model, model_path)
            joblib.dump(scaler, scaler_path)
            
            self.scalers['lead_scoring'] = scaler
            
            results = {
                'model_type': model_type,
                'mse': mse,
                'r2_score': r2,
                'cv_mean_r2': cv_scores.mean(),
                'cv_std_r2': cv_scores.std(),
                'feature_names': list(X.columns),
                'model_path': str(model_path),
                'scaler_path': str(scaler_path)
            }
            
            logger.info(f"Lead scoring model trained. R2: {r2:.3f}, CV R2: {cv_scores.mean():.3f}")
            return results
            
        except Exception as e:
            logger.error(f"Error training lead scoring model: {str(e)}")
            raise
    
    def train_signal_classification_model(self, X: pd.DataFrame, y: pd.Series, model_type: str = "random_forest") -> Dict[str, Any]:
        """Train signal classification model"""
        try:
            logger.info(f"Training signal classification model with {model_type}")
            
            # Encode target
            label_encoder = LabelEncoder()
            y_encoded = label_encoder.fit_transform(y)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Select model
            if model_type == "random_forest":
                model = RandomForestClassifier(n_estimators=100, random_state=42)
            elif model_type == "logistic_regression":
                model = LogisticRegression(random_state=42, max_iter=1000)
            elif model_type == "svm":
                model = SVC(random_state=42)
            else:
                raise ValueError(f"Unknown model type: {model_type}")
            
            # Train model
            model.fit(X_train_scaled, y_train)
            
            # Predictions
            y_pred = model.predict(X_test_scaled)
            
            # Evaluation
            accuracy = accuracy_score(y_test, y_pred)
            class_report = classification_report(y_test, y_pred, target_names=label_encoder.classes_, output_dict=True)
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='accuracy')
            
            # Save model, scaler, and encoder
            model_path = self.model_dir / "signal_classification_model.pkl"
            scaler_path = self.model_dir / "signal_classification_scaler.pkl"
            encoder_path = self.model_dir / "signal_classification_encoder.pkl"
            
            joblib.dump(model, model_path)
            joblib.dump(scaler, scaler_path)
            joblib.dump(label_encoder, encoder_path)
            
            self.scalers['signal_classification'] = scaler
            self.encoders['signal_classification'] = label_encoder
            
            results = {
                'model_type': model_type,
                'accuracy': accuracy,
                'cv_mean_accuracy': cv_scores.mean(),
                'cv_std_accuracy': cv_scores.std(),
                'classification_report': class_report,
                'classes': list(label_encoder.classes_),
                'feature_names': list(X.columns),
                'model_path': str(model_path),
                'scaler_path': str(scaler_path),
                'encoder_path': str(encoder_path)
            }
            
            logger.info(f"Signal classification model trained. Accuracy: {accuracy:.3f}, CV Accuracy: {cv_scores.mean():.3f}")
            return results
            
        except Exception as e:
            logger.error(f"Error training signal classification model: {str(e)}")
            raise
    
    def train_fuel_demand_model(self, X: pd.DataFrame, y: pd.DataFrame, model_type: str = "random_forest") -> Dict[str, Any]:
        """Train fuel demand prediction model (multi-output)"""
        try:
            logger.info(f"Training fuel demand model with {model_type}")
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            results = {}
            
            # Train separate model for each fuel product
            for fuel_product in y.columns:
                logger.info(f"Training model for {fuel_product}")
                
                # Select model
                if model_type == "random_forest":
                    model = RandomForestRegressor(n_estimators=100, random_state=42)
                elif model_type == "linear_regression":
                    model = LinearRegression()
                elif model_type == "svr":
                    model = SVR()
                else:
                    raise ValueError(f"Unknown model type: {model_type}")
                
                # Train model
                model.fit(X_train_scaled, y_train[fuel_product])
                
                # Predictions
                y_pred = model.predict(X_test_scaled)
                
                # Evaluation
                mse = mean_squared_error(y_test[fuel_product], y_pred)
                r2 = r2_score(y_test[fuel_product], y_pred)
                
                # Cross-validation
                cv_scores = cross_val_score(model, X_train_scaled, y_train[fuel_product], cv=5, scoring='r2')
                
                # Save model
                model_path = self.model_dir / f"fuel_demand_{fuel_product}_model.pkl"
                joblib.dump(model, model_path)
                
                results[fuel_product] = {
                    'mse': mse,
                    'r2_score': r2,
                    'cv_mean_r2': cv_scores.mean(),
                    'cv_std_r2': cv_scores.std(),
                    'model_path': str(model_path)
                }
                
                logger.info(f"{fuel_product} model trained. R2: {r2:.3f}")
            
            # Save scaler
            scaler_path = self.model_dir / "fuel_demand_scaler.pkl"
            joblib.dump(scaler, scaler_path)
            self.scalers['fuel_demand'] = scaler
            
            results['scaler_path'] = str(scaler_path)
            results['feature_names'] = list(X.columns)
            results['fuel_products'] = list(y.columns)
            
            return results
            
        except Exception as e:
            logger.error(f"Error training fuel demand model: {str(e)}")
            raise
    
    def train_text_classification_model(self, texts: pd.Series, labels: pd.Series, model_type: str = "random_forest") -> Dict[str, Any]:
        """Train text-based classification model using TF-IDF"""
        try:
            logger.info(f"Training text classification model with {model_type}")
            
            # Create TF-IDF features
            vectorizer = TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1, 2))
            X_tfidf = vectorizer.fit_transform(texts)
            
            # Encode labels
            label_encoder = LabelEncoder()
            y_encoded = label_encoder.fit_transform(labels)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X_tfidf, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)
            
            # Select model
            if model_type == "random_forest":
                model = RandomForestClassifier(n_estimators=100, random_state=42)
            elif model_type == "logistic_regression":
                model = LogisticRegression(random_state=42, max_iter=1000)
            elif model_type == "svm":
                model = SVC(random_state=42)
            else:
                raise ValueError(f"Unknown model type: {model_type}")
            
            # Train model
            model.fit(X_train, y_train)
            
            # Predictions
            y_pred = model.predict(X_test)
            
            # Evaluation
            accuracy = accuracy_score(y_test, y_pred)
            class_report = classification_report(y_test, y_pred, target_names=label_encoder.classes_, output_dict=True)
            
            # Save model, vectorizer, and encoder
            model_path = self.model_dir / "text_classification_model.pkl"
            vectorizer_path = self.model_dir / "text_vectorizer.pkl"
            encoder_path = self.model_dir / "text_classification_encoder.pkl"
            
            joblib.dump(model, model_path)
            joblib.dump(vectorizer, vectorizer_path)
            joblib.dump(label_encoder, encoder_path)
            
            self.vectorizers['text_classification'] = vectorizer
            self.encoders['text_classification'] = label_encoder
            
            results = {
                'model_type': model_type,
                'accuracy': accuracy,
                'classification_report': class_report,
                'classes': list(label_encoder.classes_),
                'feature_count': X_tfidf.shape[1],
                'model_path': str(model_path),
                'vectorizer_path': str(vectorizer_path),
                'encoder_path': str(encoder_path)
            }
            
            logger.info(f"Text classification model trained. Accuracy: {accuracy:.3f}")
            return results
            
        except Exception as e:
            logger.error(f"Error training text classification model: {str(e)}")
            raise
    
    def hyperparameter_tuning(self, X: pd.DataFrame, y: pd.Series, task_type: str) -> Dict[str, Any]:
        """Perform hyperparameter tuning for best model performance"""
        try:
            logger.info(f"Performing hyperparameter tuning for {task_type}")
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            if task_type == "regression":
                model = RandomForestRegressor(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [10, 20, None],
                    'min_samples_split': [2, 5, 10]
                }
                scoring = 'r2'
            else:  # classification
                model = RandomForestClassifier(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [10, 20, None],
                    'min_samples_split': [2, 5, 10]
                }
                scoring = 'accuracy'
            
            # Grid search
            grid_search = GridSearchCV(model, param_grid, cv=5, scoring=scoring, n_jobs=-1)
            grid_search.fit(X_train_scaled, y_train)
            
            # Best model
            best_model = grid_search.best_estimator_
            y_pred = best_model.predict(X_test_scaled)
            
            if task_type == "regression":
                r2 = r2_score(y_test, y_pred)
                mse = mean_squared_error(y_test, y_pred)
                results = {
                    'best_params': grid_search.best_params_,
                    'best_score': grid_search.best_score_,
                    'test_r2': r2,
                    'test_mse': mse
                }
            else:
                accuracy = accuracy_score(y_test, y_pred)
                results = {
                    'best_params': grid_search.best_params_,
                    'best_score': grid_search.best_score_,
                    'test_accuracy': accuracy
                }
            
            # Save best model
            model_path = self.model_dir / f"best_{task_type}_model.pkl"
            joblib.dump(best_model, model_path)
            results['model_path'] = str(model_path)
            
            logger.info(f"Hyperparameter tuning completed. Best score: {grid_search.best_score_:.3f}")
            return results
            
        except Exception as e:
            logger.error(f"Error in hyperparameter tuning: {str(e)}")
            raise
    
    def load_model(self, model_name: str) -> Any:
        """Load a trained model"""
        try:
            model_path = self.model_dir / f"{model_name}_model.pkl"
            model = joblib.load(model_path)
            logger.info(f"Loaded model: {model_name}")
            return model
        except Exception as e:
            logger.error(f"Error loading model {model_name}: {str(e)}")
            raise
    
    def load_preprocessor(self, preprocessor_name: str) -> Any:
        """Load scaler, encoder, or vectorizer"""
        try:
            preprocessor_path = self.model_dir / f"{preprocessor_name}.pkl"
            preprocessor = joblib.load(preprocessor_path)
            logger.info(f"Loaded preprocessor: {preprocessor_name}")
            return preprocessor
        except Exception as e:
            logger.error(f"Error loading preprocessor {preprocessor_name}: {str(e)}")
            raise
