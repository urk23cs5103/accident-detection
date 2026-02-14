import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import pickle
import os

def create_enhanced_dataset(n_samples=10000):
    """Create a realistic synthetic dataset for accident prediction"""
    np.random.seed(42)
    
    print(f"Generating {n_samples} samples...")
    
    data = {
        'speed': np.random.randint(0, 150, n_samples),
        'brake': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'tilt': np.random.uniform(-45, 45, n_samples),
        'weather': np.random.choice([0, 1, 2, 3], n_samples, p=[0.6, 0.25, 0.1, 0.05]),
        'road_condition': np.random.choice([0, 1, 2], n_samples, p=[0.7, 0.25, 0.05]),
        'time_of_day': np.random.choice([0, 1, 2, 3], n_samples, p=[0.4, 0.3, 0.15, 0.15]),
        'driver_fatigue': np.random.choice([0, 1], n_samples, p=[0.8, 0.2])
    }
    
    # Create realistic accident logic based on risk factors
    accident = []
    for i in range(n_samples):
        risk_score = 0
        
        # Speed factor (higher speed = higher risk)
        if data['speed'][i] > 100:
            risk_score += 3
        elif data['speed'][i] > 80:
            risk_score += 2
        elif data['speed'][i] > 60:
            risk_score += 1
        
        # Brake factor (sudden braking indicates risk)
        if data['brake'][i] == 1:
            risk_score += 2
        
        # Tilt factor (vehicle instability)
        if abs(data['tilt'][i]) > 30:
            risk_score += 3
        elif abs(data['tilt'][i]) > 15:
            risk_score += 1
        
        # Weather factor
        if data['weather'][i] >= 2:  # Snow or Fog
            risk_score += 2
        elif data['weather'][i] == 1:  # Rain
            risk_score += 1
        
        # Road condition factor
        if data['road_condition'][i] == 2:  # Icy
            risk_score += 2
        elif data['road_condition'][i] == 1:  # Wet
            risk_score += 1
        
        # Time factor (night/dusk more risky)
        if data['time_of_day'][i] in [1, 3]:
            risk_score += 1
        
        # Fatigue factor
        if data['driver_fatigue'][i] == 1:
            risk_score += 2
        
        # Add some randomness to make it more realistic
        risk_score += np.random.normal(0, 0.5)
        
        # Convert risk score to probability using sigmoid function
        accident_prob = 1 / (1 + np.exp(-0.5 * (risk_score - 4)))
        accident.append(1 if np.random.random() < accident_prob else 0)
    
    data['accident'] = accident
    
    df = pd.DataFrame(data)
    print(f"Dataset created with {df['accident'].sum()} accidents out of {n_samples} samples")
    print(f"Accident rate: {df['accident'].mean():.2%}")
    
    return df

def train_models():
    """Train multiple machine learning models"""
    print("=" * 60)
    print("ACCIDENT PREDICTION MODEL TRAINING")
    print("=" * 60)
    
    # Create dataset
    df = create_enhanced_dataset(10000)
    
    # Define features and target
    features = ['speed', 'brake', 'tilt', 'weather', 'road_condition', 'time_of_day', 'driver_fatigue']
    X = df[features]
    y = df['accident']
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print(f"\nTraining set size: {len(X_train)}")
    print(f"Test set size: {len(X_test)}")
    print(f"Accident rate in training: {y_train.mean():.2%}")
    print(f"Accident rate in test: {y_test.mean():.2%}")
    
    # Create models directory
    os.makedirs('models', exist_ok=True)
    
    # Train Random Forest Model
    print("\n" + "-" * 60)
    print("Training Random Forest Classifier...")
    print("-" * 60)
    
    rf_model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight='balanced'
    )
    
    rf_model.fit(X_train, y_train)
    
    # Evaluate Random Forest
    rf_pred = rf_model.predict(X_test)
    rf_accuracy = accuracy_score(y_test, rf_pred)
    
    print(f"\nRandom Forest Accuracy: {rf_accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, rf_pred, target_names=['No Accident', 'Accident']))
    
    # Cross-validation
    cv_scores = cross_val_score(rf_model, X, y, cv=5)
    print(f"\nCross-Validation Scores: {cv_scores}")
    print(f"Mean CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    
    # Feature importance
    print("\nFeature Importance:")
    for feature, importance in zip(features, rf_model.feature_importances_):
        print(f"  {feature}: {importance:.4f}")
    
    # Save Random Forest model
    pickle.dump(rf_model, open("models/accident_model.pkl", "wb"))
    print("\n✓ Random Forest model saved as 'models/accident_model.pkl'")
    
    # Train Gradient Boosting Model
    print("\n" + "-" * 60)
    print("Training Gradient Boosting Classifier...")
    print("-" * 60)
    
    gb_model = GradientBoostingClassifier(
        n_estimators=200,
        learning_rate=0.1,
        max_depth=5,
        random_state=42
    )
    
    gb_model.fit(X_train, y_train)
    
    # Evaluate Gradient Boosting
    gb_pred = gb_model.predict(X_test)
    gb_accuracy = accuracy_score(y_test, gb_pred)
    
    print(f"\nGradient Boosting Accuracy: {gb_accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, gb_pred, target_names=['No Accident', 'Accident']))
    
    # Save Gradient Boosting model
    pickle.dump(gb_model, open("models/gb_model.pkl", "wb"))
    print("\n✓ Gradient Boosting model saved as 'models/gb_model.pkl'")
    
    # Confusion Matrix
    print("\n" + "-" * 60)
    print("Confusion Matrix (Random Forest):")
    print("-" * 60)
    cm = confusion_matrix(y_test, rf_pred)
    print(cm)
    print(f"\nTrue Negatives: {cm[0][0]}")
    print(f"False Positives: {cm[0][1]}")
    print(f"False Negatives: {cm[1][0]}")
    print(f"True Positives: {cm[1][1]}")
    
    # Model comparison
    print("\n" + "=" * 60)
    print("MODEL COMPARISON")
    print("=" * 60)
    print(f"Random Forest Accuracy: {rf_accuracy:.4f}")
    print(f"Gradient Boosting Accuracy: {gb_accuracy:.4f}")
    
    if rf_accuracy > gb_accuracy:
        print("\n✓ Random Forest performs better and is set as the primary model")
    else:
        print("\n✓ Gradient Boosting performs better")
    
    print("\n" + "=" * 60)
    print("TRAINING COMPLETE!")
    print("=" * 60)
    print("\nModels saved in 'models/' directory")
    print("You can now run the Flask application with: python app.py")

if __name__ == "__main__":
    train_models()