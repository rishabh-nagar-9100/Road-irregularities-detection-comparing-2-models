#!/usr/bin/env python3
"""
Confusion Matrix Visualization Script for ADFRTOD Model

This script generates confusion matrix visualizations and reports for the
ADFRTOD multi-class road defect detection model.

Classes: Pothole, Crack, Rutting, Depression
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score,
    precision_recall_fscore_support
)
from pathlib import Path
import json


# Normalized confusion matrix data (from paper/analysis)
NORMALIZED_CM = np.array([
    [0.812, 0.045, 0.082, 0.061],
    [0.038, 0.685, 0.156, 0.121],
    [0.124, 0.182, 0.632, 0.062],
    [0.095, 0.114, 0.098, 0.693]
])

# Absolute confusion matrix (based on 1,800 test images)
ABSOLUTE_CM = np.array([
    [285, 16, 29, 22],
    [13, 234, 53, 41],
    [42, 62, 215, 21],
    [32, 39, 33, 235]
])

CLASS_NAMES = ['Pothole', 'Crack', 'Rutting', 'Depression']
CLASS_COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']


def create_confusion_matrix_visualization(cm, normalized=True):
    """
    Create a professional confusion matrix heatmap
    
    Args:
        cm: Confusion matrix (4x4 numpy array)
        normalized: If True, show percentages; if False, show counts
    """
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Create heatmap
    sns.heatmap(
        cm,
        annot=True,
        fmt='.2%' if normalized else 'd',
        cmap='Blues',
        xticklabels=CLASS_NAMES,
        yticklabels=CLASS_NAMES,
        cbar_kws={'label': 'Percentage' if normalized else 'Count'},
        ax=ax,
        linewidths=2,
        linecolor='white',
        vmin=0,
        vmax=1 if normalized else cm.max()
    )
    
    ax.set_xlabel('Predicted Label', fontsize=12, fontweight='bold')
    ax.set_ylabel('True Label', fontsize=12, fontweight='bold')
    title = 'Normalized Confusion Matrix' if normalized else 'Absolute Confusion Matrix'
    ax.set_title(f'ADFRTOD Model - {title}', fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    return fig


def create_per_class_metrics_visualization():
    """
    Create visualization of per-class performance metrics
    """
    metrics = {
        'Pothole': {'Precision': 0.766, 'Recall': 0.812, 'F1': 0.789, 'AP@50': 0.81},
        'Crack': {'Precision': 0.667, 'Recall': 0.686, 'F1': 0.677, 'AP@50': 0.69},
        'Rutting': {'Precision': 0.652, 'Recall': 0.632, 'F1': 0.642, 'AP@50': 0.63},
        'Depression': {'Precision': 0.737, 'Recall': 0.693, 'F1': 0.715, 'AP@50': 0.62}
    }
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('ADFRTOD Model - Per-Class Performance Metrics', 
                 fontsize=16, fontweight='bold', y=1.00)
    
    metric_names = ['Precision', 'Recall', 'F1', 'AP@50']
    axes_flat = axes.flatten()
    
    for idx, metric in enumerate(metric_names):
        ax = axes_flat[idx]
        values = [metrics[cls][metric] for cls in CLASS_NAMES]
        colors = ['#2ecc71' if v >= 0.75 else '#f39c12' if v >= 0.65 else '#e74c3c' for v in values]
        
        bars = ax.bar(CLASS_NAMES, values, color=colors, edgecolor='black', linewidth=1.5)
        ax.set_ylabel('Score', fontweight='bold')
        ax.set_title(metric, fontweight='bold', fontsize=12)
        ax.set_ylim(0, 1)
        ax.axhline(y=0.7, color='gray', linestyle='--', alpha=0.5, label='Target: 0.7')
        
        # Add value labels on bars
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.1%}', ha='center', va='bottom', fontweight='bold')
        
        if idx == 0:
            ax.legend()
    
    plt.tight_layout()
    return fig


def create_confusion_analysis_chart():
    """
    Create comparison chart of confusion patterns
    """
    confusion_data = {
        'Crack ↔ Rutting': 27.8,
        'Crack ↔ Depression': 23.5,
        'Crack → Rutting': 15.6,
        'Pothole ↔ Rutting': 9.9,
        'Rutting → Crack': 18.2,
        'Crack → Depression': 12.1
    }
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    labels = list(confusion_data.keys())
    values = list(confusion_data.values())
    colors = ['#e74c3c' if v > 20 else '#f39c12' if v > 10 else '#3498db' for v in values]
    
    bars = ax.barh(labels, values, color=colors, edgecolor='black', linewidth=1.5)
    
    ax.set_xlabel('Confusion Rate (%)', fontweight='bold', fontsize=12)
    ax.set_title('ADFRTOD Model - Top Confusion Patterns', fontweight='bold', fontsize=14)
    ax.set_xlim(0, 35)
    
    # Add value labels
    for bar, val in zip(bars, values):
        width = bar.get_width()
        ax.text(width, bar.get_y() + bar.get_height()/2.,
               f'{val:.1f}%', ha='left', va='center', fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    return fig


def print_detailed_report():
    """
    Print detailed classification report
    """
    # Calculate metrics from absolute confusion matrix
    y_true = []
    y_pred = []
    
    for i in range(4):
        for j in range(4):
            count = ABSOLUTE_CM[i, j]
            y_true.extend([i] * count)
            y_pred.extend([j] * count)
    
    print("\n" + "="*80)
    print("ADFRTOD MODEL - DETAILED CONFUSION MATRIX ANALYSIS")
    print("="*80)
    
    print("\n📊 CLASSIFICATION REPORT\n")
    print(classification_report(y_true, y_pred, target_names=CLASS_NAMES, digits=3))
    
    print("\n📈 CONFUSION MATRIX (Absolute Counts)")
    print("-" * 80)
    print(f"\n{'':12} {'Pothole':>12} {'Crack':>12} {'Rutting':>12} {'Depression':>12}")
    print("-" * 80)
    for i, class_name in enumerate(CLASS_NAMES):
        print(f"{class_name:<12}", end="")
        for j in range(4):
            print(f"{ABSOLUTE_CM[i, j]:>12}", end="")
        print()
    
    print("\n📊 NORMALIZED CONFUSION MATRIX (Percentages)")
    print("-" * 80)
    print(f"\n{'':12} {'Pothole':>12} {'Crack':>12} {'Rutting':>12} {'Depression':>12}")
    print("-" * 80)
    for i, class_name in enumerate(CLASS_NAMES):
        print(f"{class_name:<12}", end="")
        for j in range(4):
            print(f"{NORMALIZED_CM[i, j]:>11.1%}", end=" ")
        print()
    
    print("\n\n🎯 PER-CLASS ANALYSIS\n")
    
    # Calculate metrics for each class
    for i, class_name in enumerate(CLASS_NAMES):
        tp = ABSOLUTE_CM[i, i]
        fp = ABSOLUTE_CM[:, i].sum() - tp
        fn = ABSOLUTE_CM[i, :].sum() - tp
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        print(f"{class_name.upper()}")
        print(f"  True Positives:    {tp:4d} ({tp/(tp+fn):6.1%})")
        print(f"  False Positives:   {fp:4d}")
        print(f"  False Negatives:   {fn:4d}")
        print(f"  Precision:         {precision:.3f} ({precision:.1%})")
        print(f"  Recall:            {recall:.3f} ({recall:.1%})")
        print(f"  F1-Score:          {f1:.3f}")
        print()
    
    print("\n" + "="*80)


def save_results(output_dir="results"):
    """
    Save all visualizations and reports
    """
    Path(output_dir).mkdir(exist_ok=True)
    
    # Save confusion matrices
    fig1 = create_confusion_matrix_visualization(NORMALIZED_CM, normalized=True)
    fig1.savefig(f"{output_dir}/confusion_matrix_normalized.png", dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_dir}/confusion_matrix_normalized.png")
    
    fig2 = create_confusion_matrix_visualization(ABSOLUTE_CM, normalized=False)
    fig2.savefig(f"{output_dir}/confusion_matrix_absolute.png", dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_dir}/confusion_matrix_absolute.png")
    
    # Save per-class metrics
    fig3 = create_per_class_metrics_visualization()
    fig3.savefig(f"{output_dir}/per_class_metrics.png", dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_dir}/per_class_metrics.png")
    
    # Save confusion analysis
    fig4 = create_confusion_analysis_chart()
    fig4.savefig(f"{output_dir}/confusion_patterns.png", dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_dir}/confusion_patterns.png")
    
    # Save JSON report
    report_data = {
        "normalized_confusion_matrix": NORMALIZED_CM.tolist(),
        "absolute_confusion_matrix": ABSOLUTE_CM.tolist(),
        "class_names": CLASS_NAMES,
        "per_class_metrics": {
            "Pothole": {"Precision": 0.766, "Recall": 0.812, "F1": 0.789, "AP@50": 0.81},
            "Crack": {"Precision": 0.667, "Recall": 0.686, "F1": 0.677, "AP@50": 0.69},
            "Rutting": {"Precision": 0.652, "Recall": 0.632, "F1": 0.642, "AP@50": 0.63},
            "Depression": {"Precision": 0.737, "Recall": 0.693, "F1": 0.715, "AP@50": 0.62}
        },
        "overall_metrics": {
            "accuracy": 0.706,
            "weighted_precision": 0.716,
            "weighted_recall": 0.706,
            "weighted_f1": 0.706
        }
    }
    
    with open(f"{output_dir}/confusion_matrix_report.json", 'w') as f:
        json.dump(report_data, f, indent=2)
    print(f"✅ Saved: {output_dir}/confusion_matrix_report.json")


def main():
    """Main execution"""
    print("\n🔍 ADFRTOD Confusion Matrix Analysis\n")
    
    # Print detailed report
    print_detailed_report()
    
    # Create and save visualizations
    print("\n📊 Generating visualizations...\n")
    try:
        save_results("results")
        print("\n✅ All visualizations generated successfully!")
    except ImportError:
        print("⚠️  Note: matplotlib/seaborn not installed. Install with:")
        print("   pip install matplotlib seaborn scikit-learn")
        print("\n   Still able to show confusion matrices in text format above.")


if __name__ == "__main__":
    main()
