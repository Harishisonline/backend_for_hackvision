"""
Simple Confusion Matrix Display for Training and Testing
Shows key metrics through confusion matrices.
"""
import json
import os


def display_confusion_matrices():
    """Display training and testing confusion matrices with key metrics."""
    results_file = "training_results_ransomware2024.json"
    
    if not os.path.exists(results_file):
        print(f"[ERROR] Results file not found: {results_file}")
        return
    
    # Load results
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    # Get test set metrics (new format)
    test_metrics = results.get('test_metrics', {})
    if not test_metrics:
        # Old format compatibility
        cm = results.get('confusion_matrix', {})
        accuracy = results.get('accuracy', 0) * 100
        precision = results.get('precision', 0) * 100
        recall = results.get('recall', 0) * 100
        f1_score = results.get('f1_score', 0) * 100
        tn = cm.get('tn', 0)
        fp = cm.get('fp', 0)
        fn = cm.get('fn', 0)
        tp = cm.get('tp', 0)
        train_metrics = None
    else:
        # New format with both training and test
        cm = test_metrics.get('confusion_matrix', {})
        accuracy = test_metrics.get('accuracy', 0) * 100
        precision = test_metrics.get('precision', 0) * 100
        recall = test_metrics.get('recall', 0) * 100
        f1_score = test_metrics.get('f1_score', 0) * 100
        tn = cm.get('tn', 0)
        fp = cm.get('fp', 0)
        fn = cm.get('fn', 0)
        tp = cm.get('tp', 0)
        
        # Get training metrics
        train_metrics = results.get('training_metrics', {})
    
    # Dataset info
    train_size = results.get('training_set_size', 0)
    test_size = results.get('test_set_size', 0)
    total_size = results.get('dataset_size', 0)
    
    print("="*70)
    print("RANSOMWARE DETECTION MODEL - CONFUSION MATRIX & METRICS")
    print("="*70)
    
    # Dataset split
    print(f"\nDataset Split:")
    print(f"  Training Set: {train_size:,} samples (80%)")
    print(f"  Test Set:     {test_size:,} samples (20%)")
    print(f"  Total:        {total_size:,} samples")
    
    # TRAINING SET CONFUSION MATRIX (if available)
    if train_metrics:
        train_cm = train_metrics.get('confusion_matrix', {})
        train_tn = train_cm.get('tn', 0)
        train_fp = train_cm.get('fp', 0)
        train_fn = train_cm.get('fn', 0)
        train_tp = train_cm.get('tp', 0)
        train_acc = train_metrics.get('accuracy', 0) * 100
        train_prec = train_metrics.get('precision', 0) * 100
        train_rec = train_metrics.get('recall', 0) * 100
        train_f1 = train_metrics.get('f1_score', 0) * 100
        
        print("\n" + "="*70)
        print("TRAINING SET CONFUSION MATRIX")
        print("="*70)
        print("\n                    Predicted")
        print("                 Benign    Malicious")
        print("  Actual  Benign    {:4d}        {:4d}".format(train_tn, train_fp))
        print("         Malicious   {:4d}        {:4d}".format(train_fn, train_tp))
        print("\nKey Metrics:")
        print(f"  Accuracy:  {train_acc:6.2f}%")
        print(f"  Precision: {train_prec:6.2f}%")
        print(f"  Recall:    {train_rec:6.2f}%")
        print(f"  F1 Score:  {train_f1:6.2f}%")
    
    # TEST SET CONFUSION MATRIX
    print("\n" + "="*70)
    print("TEST SET CONFUSION MATRIX")
    print("="*70)
    print("\n                    Predicted")
    print("                 Benign    Malicious")
    print("  Actual  Benign    {:4d}        {:4d}".format(tn, fp))
    print("         Malicious   {:4d}        {:4d}".format(fn, tp))
    
    print("\n" + "-"*70)
    print("KEY METRICS (Test Set)")
    print("-"*70)
    print(f"Accuracy:  {accuracy:6.2f}%")
    print(f"Precision: {precision:6.2f}%")
    print(f"Recall:    {recall:6.2f}%")
    print(f"F1 Score:  {f1_score:6.2f}%")
    
    print("\n" + "-"*70)
    print("CLASSIFICATION BREAKDOWN")
    print("-"*70)
    print(f"True Positives (TP):  {tp:4d}  - Correctly identified ransomware")
    print(f"True Negatives (TN):  {tn:4d}  - Correctly identified benign files")
    print(f"False Positives (FP): {fp:4d}  - Benign files flagged as malicious")
    print(f"False Negatives (FN):  {fn:4d}  - Ransomware missed")
    
    # Calculate rates
    total = tn + fp + fn + tp
    tpr = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
    tnr = (tn / (tn + fp) * 100) if (tn + fp) > 0 else 0
    fpr = (fp / (fp + tn) * 100) if (fp + tn) > 0 else 0
    fnr = (fn / (fn + tp) * 100) if (fn + tp) > 0 else 0
    
    print("\n" + "-"*70)
    print("CLASSIFICATION RATES")
    print("-"*70)
    print(f"True Positive Rate:  {tpr:6.2f}%  (Target: >90%)")
    print(f"True Negative Rate:   {tnr:6.2f}%  (Target: >90%)")
    print(f"False Positive Rate: {fpr:6.2f}%  (Target: <5%)")
    print(f"False Negative Rate:  {fnr:6.2f}%  (Target: <5%)")
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Model Performance: {'EXCELLENT' if accuracy >= 95 else 'GOOD'}")
    print(f"False Alarm Rate:  {fpr:.2f}% ({'LOW' if fpr < 5 else 'MODERATE'})")
    print(f"Miss Rate:         {fnr:.2f}% ({'LOW' if fnr < 5 else 'MODERATE'})")
    print(f"Model Status:      {'PRODUCTION READY' if accuracy >= 95 and fpr < 5 else 'NEEDS IMPROVEMENT'}")
    print("="*70)


if __name__ == "__main__":
    display_confusion_matrices()
