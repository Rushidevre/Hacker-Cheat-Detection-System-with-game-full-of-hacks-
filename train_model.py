"""
Machine Learning Model Training for Anti-Cheat System
Trains behavioral anomaly detection models using collected gameplay data
"""

import pandas as pd
import numpy as np
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')


class AntiCheatTrainer:
    """
    Trains ML models to detect cheating behavior based on player data
    Supports both supervised (RandomForest) and unsupervised (IsolationForest) approaches
    """
    
    def __init__(self, data_file: str = "game_behavior.csv"):
        self.data_file = data_file
        self.model_file = "anti_cheat_model.pkl"
        self.scaler_file = "feature_scaler.pkl"
        
        # Feature columns for training
        self.feature_columns = [
            'player_velocity', 'distance_to_enemy', 'reaction_time',
            'time_between_shots', 'enemy_visible_flag'
        ]
        
        # Target column
        self.target_column = 'label'
        
        # Models
        self.rf_model = None
        self.if_model = None
        self.scaler = None
        
        print(f"[TRAINER] Anti-Cheat ML Trainer initialized")
        print(f"[TRAINER] Data source: {data_file}")
    
    def load_data(self) -> pd.DataFrame:
        """Load and preprocess the collected behavioral data"""
        try:
            df = pd.read_csv(self.data_file)
            print(f"[TRAINER] Loaded {len(df)} data points from {self.data_file}")
            
            # Data validation
            required_columns = self.feature_columns + [self.target_column]
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Clean data
            df = df.dropna()
            df = df[df['player_velocity'] >= 0]  # Remove invalid velocities
            df = df[df['reaction_time'] >= 0]  # Remove invalid reaction times
            
            print(f"[TRAINER] Data cleaned: {len(df)} valid data points")
            print(f"[TRAINER] Normal behavior: {len(df[df['label'] == 0])}")
            print(f"[TRAINER] Cheat behavior: {len(df[df['label'] == 1])}")
            
            return df
            
        except FileNotFoundError:
            print(f"[ERROR] Data file {self.data_file} not found!")
            print(f"[ERROR] Please run the game first to collect behavioral data.")
            return None
        except Exception as e:
            print(f"[ERROR] Error loading data: {e}")
            return None
    
    def prepare_features(self, df: pd.DataFrame) -> tuple:
        """Prepare features and target for ML training"""
        # Extract features
        X = df[self.feature_columns].copy()
        y = df[self.target_column].copy()
        
        # Feature engineering
        X['velocity_reaction_ratio'] = X['player_velocity'] / (X['reaction_time'] + 0.001)
        X['accuracy_proxy'] = X['distance_to_enemy'] / (X['time_between_shots'] + 0.001)
        X['speed_distance_ratio'] = X['player_velocity'] / (X['distance_to_enemy'] + 1)
        
        print(f"[TRAINER] Feature engineering completed")
        print(f"[TRAINER] Final features: {list(X.columns)}")
        
        return X, y
    
    def train_random_forest(self, X_train, y_train):
        """Train Random Forest Classifier for supervised cheat detection"""
        print(f"[TRAINER] Training Random Forest Classifier...")
        
        self.rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        self.rf_model.fit(X_train, y_train)
        print(f"[TRAINER] Random Forest trained successfully")
        
        return self.rf_model
    
    def train_isolation_forest(self, X_train):
        """Train Isolation Forest for unsupervised anomaly detection"""
        print(f"[TRAINER] Training Isolation Forest...")
        
        self.if_model = IsolationForest(
            n_estimators=100,
            contamination=0.1,  # Expect 10% anomalies
            random_state=42,
            n_jobs=-1
        )
        
        self.if_model.fit(X_train)
        print(f"[TRAINER] Isolation Forest trained successfully")
        
        return self.if_model
    
    def evaluate_models(self, X_test, y_test):
        """Evaluate trained models and generate metrics"""
        results = {}
        
        # Evaluate Random Forest
        if self.rf_model:
            rf_pred = self.rf_model.predict(X_test)
            rf_accuracy = accuracy_score(y_test, rf_pred)
            rf_report = classification_report(y_test, rf_pred, output_dict=True)
            
            results['random_forest'] = {
                'accuracy': rf_accuracy,
                'report': rf_report,
                'predictions': rf_pred
            }
            
            print(f"[TRAINER] Random Forest Accuracy: {rf_accuracy:.4f}")
            print(f"[TRAINER] Random Forest Report:")
            print(classification_report(y_test, rf_pred))
        
        # Evaluate Isolation Forest
        if self.if_model:
            if_pred = self.if_model.predict(X_test)
            # Convert -1/1 to 0/1 for consistency
            if_pred_binary = [0 if pred == -1 else 1 for pred in if_pred]
            
            if_accuracy = accuracy_score(y_test, if_pred_binary)
            if_report = classification_report(y_test, if_pred_binary, output_dict=True)
            
            results['isolation_forest'] = {
                'accuracy': if_accuracy,
                'report': if_report,
                'predictions': if_pred_binary
            }
            
            print(f"[TRAINER] Isolation Forest Accuracy: {if_accuracy:.4f}")
            print(f"[TRAINER] Isolation Forest Report:")
            print(classification_report(y_test, if_pred_binary))
        
        return results
    
    def plot_confusion_matrix(self, y_true, y_pred, model_name: str):
        """Plot confusion matrix for model evaluation"""
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=['Normal', 'Cheat'],
                   yticklabels=['Normal', 'Cheat'])
        plt.title(f'Confusion Matrix - {model_name}')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.tight_layout()
        plt.savefig(f'confusion_matrix_{model_name.lower().replace(" ", "_")}.png')
        plt.close()
        
        print(f"[TRAINER] Confusion matrix saved for {model_name}")
    
    def plot_feature_importance(self):
        """Plot feature importance for Random Forest model"""
        if not self.rf_model:
            print(f"[TRAINER] No Random Forest model available for feature importance")
            return
        
        # Get feature names from the training data
        feature_names = [f'feature_{i}' for i in range(len(self.rf_model.feature_importances_))]
        importances = self.rf_model.feature_importances_
        
        plt.figure(figsize=(10, 6))
        indices = np.argsort(importances)[::-1]
        
        plt.title("Feature Importance - Random Forest")
        plt.bar(range(len(importances)), importances[indices])
        plt.xticks(range(len(importances)), [feature_names[i] for i in indices], rotation=45)
        plt.tight_layout()
        plt.savefig('feature_importance.png')
        plt.close()
        
        print(f"[TRAINER] Feature importance plot saved")
        print("[TRAINER] Top features:")
        for i in indices[:5]:
            print(f"  - {feature_names[i]}: {importances[i]:.4f}")
    
    def save_models(self):
        """Save trained models and scaler to disk"""
        if self.rf_model:
            with open(self.model_file, 'wb') as f:
                pickle.dump(self.rf_model, f)
            print(f"[TRAINER] Random Forest model saved to {self.model_file}")
        
        if self.scaler:
            with open(self.scaler_file, 'wb') as f:
                pickle.dump(self.scaler, f)
            print(f"[TRAINER] Feature scaler saved to {self.scaler_file}")
    
    def train_complete_pipeline(self):
        """Complete training pipeline from data loading to model saving"""
        print(f"[TRAINER] Starting complete training pipeline...")
        
        # Load and prepare data
        df = self.load_data()
        if df is None:
            return False
        
        X, y = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        print(f"[TRAINER] Data split: {len(X_train)} training, {len(X_test)} testing")
        
        # Train models
        self.train_random_forest(X_train_scaled, y_train)
        self.train_isolation_forest(X_train_scaled)
        
        # Evaluate models
        results = self.evaluate_models(X_test_scaled, y_test)
        
        # Generate plots
        if 'random_forest' in results:
            self.plot_confusion_matrix(y_test, results['random_forest']['predictions'], 'Random Forest')
        
        self.plot_feature_importance()
        
        # Save models
        self.save_models()
        
        print(f"[TRAINER] Training pipeline completed successfully!")
        return True


def main():
    """Main training function"""
    print("=" * 60)
    print("ANTI-CHEAT ML MODEL TRAINER")
    print("=" * 60)
    
    trainer = AntiCheatTrainer()
    success = trainer.train_complete_pipeline()
    
    if success:
        print("\n" + "=" * 60)
        print("TRAINING COMPLETED SUCCESSFULLY!")
        print("Models saved: anti_cheat_model.pkl, feature_scaler.pkl")
        print("Visualization files: confusion_matrix_*.png, feature_importance.png")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("TRAINING FAILED!")
        print("Please check data collection and try again.")
        print("=" * 60)


if __name__ == "__main__":
    main()
