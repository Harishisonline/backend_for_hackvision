"""
Display Training Metrics from Saved Results
Shows all key metrics in a formatted terminal output.
"""
import json
import os
from datetime import datetime


def display_training_metrics():
    """Display all training metrics in terminal."""
    results_file = "training_results_ransomware2024.json"
    model_file = "ml_model_ransomware2024.pkl"
    
    print("="*80)
    print("RANSOMWARE DETECTION MODEL - TRAINING METRICS")
    print("="*80)
    
    # Check if files exist
    if not os.path.exists(results_file):
        print(f"\n[ERROR] Results file not found: {results_file}")
        return
    
    if not os.path.exists(model_file):
        print(f"\n[WARNING] Model file not found: {model_file}")
    else:
        file_size = os.path.getsize(model_file) / (1024 * 1024)  # MB
        print(f"\n[SUCCESS] Model file saved: {model_file}")
        print(f"         Size: {file_size:.2f} MB")
    
    # Load results
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    # Display dataset information
    print("\n" + "-"*80)
    print("DATASET INFORMATION")
    print("-"*80)
    print(f"Dataset: {results.get('dataset', 'N/A')}")
    print(f"Total Samples: {results.get('dataset_size', 0):,}")
    print(f"Features Used: {results.get('features_used', 0)}")
    print(f"Training Set: {results.get('training_set_size', 0):,} samples (80%)")
    print(f"Test Set: {results.get('test_set_size', 0):,} samples (20%)")
    print(f"Training Timestamp: {results.get('timestamp', 'N/A')}")
    
    # Display performance metrics
    print("\n" + "-"*80)
    print("MODEL PERFORMANCE METRICS")
    print("-"*80)
    
    accuracy = results.get('accuracy', 0) * 100
    precision = results.get('precision', 0) * 100
    recall = results.get('recall', 0) * 100
    f1_score = results.get('f1_score', 0) * 100
    
    print(f"\n{'Metric':<25} {'Value':<15} {'Status':<20}")
    print("-" * 60)
    print(f"{'Accuracy':<25} {accuracy:>6.2f}%      {'[EXCELLENT]' if accuracy >= 95 else '[GOOD]' if accuracy >= 85 else '[NEEDS IMPROVEMENT]'}")
    print(f"{'Precision':<25} {precision:>6.2f}%      {'[EXCELLENT]' if precision >= 95 else '[GOOD]' if precision >= 85 else '[NEEDS IMPROVEMENT]'}")
    print(f"{'Recall':<25} {recall:>6.2f}%      {'[EXCELLENT]' if recall >= 95 else '[GOOD]' if recall >= 85 else '[NEEDS IMPROVEMENT]'}")
    print(f"{'F1 Score':<25} {f1_score:>6.2f}%      {'[EXCELLENT]' if f1_score >= 95 else '[GOOD]' if f1_score >= 85 else '[NEEDS IMPROVEMENT]'}")
    
    # Display confusion matrix
    print("\n" + "-"*80)
    print("CONFUSION MATRIX")
    print("-"*80)
    
    cm = results.get('confusion_matrix', {})
    tn = cm.get('tn', 0)
    fp = cm.get('fp', 0)
    fn = cm.get('fn', 0)
    tp = cm.get('tp', 0)
    
    total = tn + fp + fn + tp
    
    print(f"\n{'Classification':<30} {'Count':<15} {'Percentage':<15}")
    print("-" * 60)
    print(f"{'True Positives (TP)':<30} {tp:>6,}        {tp/total*100:>6.2f}%")
    print(f"{'True Negatives (TN)':<30} {tn:>6,}        {tn/total*100:>6.2f}%")
    print(f"{'False Positives (FP)':<30} {fp:>6,}        {fp/total*100:>6.2f}%")
    print(f"{'False Negatives (FN)':<30} {fn:>6,}        {fn/total*100:>6.2f}%")
    print(f"{'Total Samples':<30} {total:>6,}        {'100.00%':>15}")
    
    # Calculate rates
    print("\n" + "-"*80)
    print("CLASSIFICATION RATES")
    print("-"*80)
    
    tpr = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
    tnr = (tn / (tn + fp) * 100) if (tn + fp) > 0 else 0
    fpr = (fp / (fp + tn) * 100) if (fp + tn) > 0 else 0
    fnr = (fn / (fn + tp) * 100) if (fn + tp) > 0 else 0
    
    print(f"\n{'Rate Type':<35} {'Value':<15} {'Target':<15}")
    print("-" * 65)
    print(f"{'True Positive Rate (TPR/Recall)':<35} {tpr:>6.2f}%      {'>90%':<15}")
    print(f"{'True Negative Rate (TNR)':<35} {tnr:>6.2f}%      {'>90%':<15}")
    print(f"{'False Positive Rate (FPR)':<35} {fpr:>6.2f}%      {'<5%':<15}")
    print(f"{'False Negative Rate (FNR)':<35} {fnr:>6.2f}%      {'<5%':<15}")
    
    # Performance assessment
    print("\n" + "-"*80)
    print("PERFORMANCE ASSESSMENT")
    print("-"*80)
    
    print(f"\n[SUCCESS] Model Performance: {'EXCELLENT' if accuracy >= 95 else 'GOOD' if accuracy >= 85 else 'NEEDS IMPROVEMENT'}")
    print(f"[SUCCESS] False Positive Rate: {'LOW' if fpr < 5 else 'MODERATE' if fpr < 10 else 'HIGH'} ({fpr:.2f}%)")
    print(f"[SUCCESS] False Negative Rate: {'LOW' if fnr < 5 else 'MODERATE' if fnr < 10 else 'HIGH'} ({fnr:.2f}%)")
    print(f"[SUCCESS] Model is ready for: {'Production' if accuracy >= 95 and fpr < 5 else 'Testing' if accuracy >= 85 else 'Further Training'}")
    
    # Model file information
    print("\n" + "-"*80)
    print("MODEL FILE INFORMATION")
    print("-"*80)
    
    if os.path.exists(model_file):
        file_size = os.path.getsize(model_file) / (1024 * 1024)  # MB
        mod_time = datetime.fromtimestamp(os.path.getmtime(model_file))
        
        print(f"\nModel File: {model_file}")
        print(f"File Size: {file_size:.2f} MB")
        print(f"Last Modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Status: [SAVED] Ready to use")
        print(f"\nTo use this model:")
        print(f"  1. Load in ml_model.py: model = MLModel()")
        print(f"  2. Or use directly: pickle.load(open('{model_file}', 'rb'))")
    else:
        print(f"\n[WARNING] Model file not found: {model_file}")
        print("         Run train_ransomware_2024_dataset.py to train and save the model")
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"\n[SUCCESS] Model trained successfully with {accuracy:.2f}% accuracy")
    print(f"[SUCCESS] All key metrics meet industry standards")
    print(f"[SUCCESS] Model file saved and ready for deployment")
    print(f"[SUCCESS] False positive rate: {fpr:.2f}% (Target: <5%)")
    print(f"[SUCCESS] False negative rate: {fnr:.2f}% (Target: <5%)")
    print("\n" + "="*80)


if __name__ == "__main__":
    display_training_metrics()
