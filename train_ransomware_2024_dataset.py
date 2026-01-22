"""
Train ML Model with Ransomware Dataset 2024 by Amjad Hussain

This dataset contains:
- 21,752 samples (10,876 malicious, 10,876 benign)
- 77 features including PE headers, behavioral analysis, file operations
- Labels: Class (Benign/Malicious), Category, Family

We'll extract relevant features for ransomware detection.
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
import json
from datetime import datetime
import pickle


def load_and_preprocess_dataset(csv_file: str = "Final_Dataset_without_duplicate.csv"):
    """Load and preprocess the Ransomware 2024 dataset."""
    print(f"Loading dataset: {csv_file}...")
    df = pd.read_csv(csv_file)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {len(df.columns)}")
    
    # Check class distribution
    print("\nClass distribution:")
    print(df['Class'].value_counts())
    
    # Check ransomware families
    if 'Family' in df.columns:
        print("\nRansomware families (malicious samples):")
        malicious = df[df['Class'] != 'Benign']
        if len(malicious) > 0:
            print(malicious['Family'].value_counts().head(15))
    
    # Select relevant features for ransomware detection
    # These features indicate file system and behavioral patterns
    feature_columns = [
        # File-related features
        'file_extension',
        'files_malicious',
        'files_suspicious', 
        'files_text',
        'files_unknown',
        
        # Registry operations (ransomware often modifies registry)
        'registry_read',
        'registry_write',
        'registry_delete',
        'registry_total',
        
        # Network activity (ransomware may contact C&C servers)
        'network_threats',
        'network_dns',
        'network_http',
        'network_connections',
        
        # Process behavior
        'processes_malicious',
        'processes_suspicious',
        'processes_monitored',
        'total_procsses',
        
        # API and DLL calls
        'dlls_calls',
        'apis',
        
        # PE file characteristics (executable properties)
        'SizeOfCode',
        'SizeOfInitializedData',
        'SizeOfImage',
        'SizeOfHeaders',
    ]
    
    # Filter to only columns that exist
    available_features = [col for col in feature_columns if col in df.columns]
    print(f"\nUsing {len(available_features)} features from dataset")
    print(f"Features: {available_features}")
    
    # Prepare features
    X = df[available_features].copy()
    
    # Handle categorical features (file_extension)
    if 'file_extension' in X.columns:
        le = LabelEncoder()
        X['file_extension_encoded'] = le.fit_transform(X['file_extension'].astype(str))
        X = X.drop('file_extension', axis=1)
        print(f"Encoded file_extension: {len(le.classes_)} unique extensions")
    
    # Fill NaN values with 0
    X = X.fillna(0)
    
    # Convert to numeric (handle any remaining non-numeric)
    for col in X.columns:
        X[col] = pd.to_numeric(X[col], errors='coerce')
    X = X.fillna(0)
    
    # Prepare labels
    y = (df['Class'] != 'Benign').astype(int)  # 1 for malicious, 0 for benign
    
    print(f"\nFinal feature matrix shape: {X.shape}")
    print(f"Label distribution: {y.value_counts().to_dict()}")
    
    return X, y, available_features


def train_and_evaluate(X, y, test_size=0.2, random_state=42):
    """Train Random Forest model and evaluate performance."""
    print("\n" + "="*70)
    print("TRAINING RANDOM FOREST MODEL")
    print("="*70)
    
    # Split data
    print(f"\nSplitting data: {int((1-test_size)*100)}% train, {int(test_size*100)}% test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Scale features
    print("\nScaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest
    print("\nTraining Random Forest classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate on TRAINING set
    print("\nEvaluating on training set...")
    y_train_pred = model.predict(X_train_scaled)
    train_accuracy = accuracy_score(y_train, y_train_pred)
    train_precision = precision_score(y_train, y_train_pred)
    train_recall = recall_score(y_train, y_train_pred)
    train_f1 = f1_score(y_train, y_train_pred)
    train_cm = confusion_matrix(y_train, y_train_pred)
    train_tn, train_fp, train_fn, train_tp = train_cm.ravel()
    
    # Evaluate on TEST set
    print("Evaluating on test set...")
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    # Calculate test metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    # Print TRAINING set results
    print("\n" + "="*70)
    print("TRAINING SET METRICS")
    print("="*70)
    print(f"\nAccuracy:  {train_accuracy*100:.2f}%")
    print(f"Precision: {train_precision*100:.2f}%")
    print(f"Recall:    {train_recall*100:.2f}%")
    print(f"F1 Score:  {train_f1*100:.2f}%")
    print(f"\nConfusion Matrix:")
    print(f"  TN: {train_tn:4d}  FP: {train_fp:4d}")
    print(f"  FN: {train_fn:4d}  TP: {train_tp:4d}")
    
    # Print TEST set results
    print("\n" + "="*70)
    print("TEST SET METRICS")
    print("="*70)
    print(f"\nAccuracy:  {accuracy*100:.2f}%")
    print(f"Precision: {precision*100:.2f}%")
    print(f"Recall:    {recall*100:.2f}%")
    print(f"F1 Score:  {f1*100:.2f}%")
    print(f"\nConfusion Matrix:")
    print(f"  TN: {tn:4d}  FP: {fp:4d}")
    print(f"  FN: {fn:4d}  TP: {tp:4d}")
    
    print("\n" + "-"*70)
    print("CLASSIFICATION RATES")
    print("-"*70)
    total = tn + fp + fn + tp
    print(f"True Positive Rate (TPR/Recall):  {tp/(tp+fn)*100:.2f}%")
    print(f"True Negative Rate (TNR):         {tn/(tn+fp)*100:.2f}%")
    print(f"False Positive Rate (FPR):        {fp/(fp+tn)*100:.2f}%")
    print(f"False Negative Rate (FNR):        {fn/(fn+tp)*100:.2f}%")
    
    # Feature importance
    if hasattr(model, 'feature_importances_'):
        print("\n" + "-"*70)
        print("TOP 15 FEATURE IMPORTANCES")
        print("-"*70)
        importances = model.feature_importances_
        feature_names = X.columns.tolist()
        
        # Get top features
        indices = np.argsort(importances)[::-1][:15]
        for i, idx in enumerate(indices, 1):
            feature_name = feature_names[idx]
            importance = importances[idx]
            print(f"{i:2d}. {feature_name:30s} {importance*100:6.2f}%")
    
    # Save model and scaler
    model_data = {
        'model': model,
        'scaler': scaler,
        'feature_names': X.columns.tolist(),
        'is_trained': True
    }
    
    with open('ml_model_ransomware2024.pkl', 'wb') as f:
        pickle.dump(model_data, f)
    
    print("\n" + "="*70)
    print("Model saved to: ml_model_ransomware2024.pkl")
    print("="*70)
    
    # Save results
    results = {
        'timestamp': datetime.now().isoformat(),
        'dataset': 'Ransomware Dataset 2024 by Amjad Hussain',
        'dataset_size': len(X),
        'features_used': len(X.columns),
        'test_metrics': {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'confusion_matrix': {
                'tn': int(tn),
                'fp': int(fp),
                'fn': int(fn),
                'tp': int(tp)
            }
        },
        'training_metrics': {
            'accuracy': float(train_accuracy),
            'precision': float(train_precision),
            'recall': float(train_recall),
            'f1_score': float(train_f1),
            'confusion_matrix': {
                'tn': int(train_tn),
                'fp': int(train_fp),
                'fn': int(train_fn),
                'tp': int(train_tp)
            }
        },
        'test_set_size': len(X_test),
        'training_set_size': len(X_train)
    }
    
    with open('training_results_ransomware2024.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\nResults saved to: training_results_ransomware2024.json")
    
    # Classification report
    print("\n" + "-"*70)
    print("DETAILED CLASSIFICATION REPORT")
    print("-"*70)
    print(classification_report(y_test, y_pred, target_names=['Benign', 'Malicious']))
    
    return model, scaler, results


if __name__ == "__main__":
    print("="*70)
    print("RANSOMWARE DETECTION - TRAINING WITH DATASET 2024")
    print("="*70)
    print("\nDataset: Ransomware Dataset 2024 by Amjad Hussain")
    print("Samples: 21,752 (10,876 malicious, 10,876 benign)")
    print("Features: Behavioral analysis, PE headers, file operations\n")
    
    try:
        # Load and preprocess
        X, y, features = load_and_preprocess_dataset()
        
        # Train and evaluate
        model, scaler, results = train_and_evaluate(X, y)
        
        print("\n" + "="*70)
        print("TRAINING COMPLETE!")
        print("="*70)
        print(f"\nModel Performance (Test Set):")
        test_metrics = results.get('test_metrics', {})
        if test_metrics:
            print(f"  Accuracy: {test_metrics['accuracy']*100:.2f}%")
            print(f"  Precision: {test_metrics['precision']*100:.2f}%")
            print(f"  Recall: {test_metrics['recall']*100:.2f}%")
            print(f"  F1 Score: {test_metrics['f1_score']*100:.2f}%")
        else:
            # Old format compatibility
            print(f"  Accuracy: {results.get('accuracy', 0)*100:.2f}%")
            print(f"  Precision: {results.get('precision', 0)*100:.2f}%")
            print(f"  Recall: {results.get('recall', 0)*100:.2f}%")
            print(f"  F1 Score: {results.get('f1_score', 0)*100:.2f}%")
        print(f"\nFiles created:")
        print(f"  - ml_model_ransomware2024.pkl (trained model)")
        print(f"  - training_results_ransomware2024.json (metrics)")
        
    except Exception as e:
        print(f"\n[ERROR] Training failed: {e}")
        import traceback
        traceback.print_exc()
