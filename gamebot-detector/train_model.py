import pandas as pd
import sqlite3
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import seaborn as sns
import matplotlib.pyplot as plt
from data_collector import get_all_records

def load_data():
    """Load data from SQLite database"""
    records = get_all_records()
    
    # Convert to DataFrame
    df = pd.DataFrame(records, columns=[
        'reaction_time', 'accuracy', 'movement_speed', 'clicks_per_second', 'is_bot'
    ])
    
    print(f"Loaded {len(df)} records from database")
    print(f"Bot samples: {len(df[df['is_bot'] == 1])}")
    print(f"Human samples: {len(df[df['is_bot'] == 0])}")
    
    return df

def prepare_features(df):
    """Prepare features and target for training"""
    features = ['reaction_time', 'accuracy', 'movement_speed', 'clicks_per_second']
    X = df[features]
    y = df['is_bot']
    
    return X, y

def train_model(X, y):
    """Train RandomForest classifier"""
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set size: {len(X_train)}")
    print(f"Test set size: {len(X_test)}")
    
    # Train RandomForest
    rf_model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2
    )
    
    rf_model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = rf_model.predict(X_test)
    
    # Calculate accuracy
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {accuracy:.4f}")
    
    # Print classification report
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Human', 'Bot']))
    
    # Print confusion matrix
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(cm)
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': rf_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nFeature Importance:")
    print(feature_importance)
    
    return rf_model, accuracy

def save_model(model, filename='model.pkl'):
    """Save trained model to file"""
    joblib.dump(model, filename)
    print(f"\nModel saved as {filename}")

def main():
    """Main training pipeline"""
    print("🤖 Starting ML Model Training for Bot Detection")
    print("=" * 50)
    
    # Load data
    df = load_data()
    
    # Prepare features
    X, y = prepare_features(df)
    
    # Train model
    model, accuracy = train_model(X, y)
    
    # Save model
    save_model(model)
    
    print("\n✅ Training completed successfully!")
    print(f"📊 Final Accuracy: {accuracy:.4f}")
    print("🎯 Model is ready for bot detection!")

if __name__ == "__main__":
    main()
