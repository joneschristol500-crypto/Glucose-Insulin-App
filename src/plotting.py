"""Plotting Utilities for Glucose-Insulin Simulations"""

import matplotlib.pyplot as plt
import numpy as np
from typing import Optional, List, Tuple


def plot_simulation(
    t: np.ndarray,
    G: np.ndarray,
    X: Optional[np.ndarray] = None,
    I: Optional[np.ndarray] = None,
    U: Optional[np.ndarray] = None,
    D: Optional[np.ndarray] = None,
    meal_times: Optional[List[float]] = None,
    setpoint: Optional[float] = None,
    figsize: Tuple[float, float] = (12, 8),
) -> plt.Figure:
    """
    Create comprehensive plot of simulation results.
    
    Args:
        t: time array (min)
        G: glucose array (mg/dL)
        X: insulin action array (optional)
        I: insulin array (optional)
        U: insulin input array (optional)
        D: meal disturbance array (optional)
        meal_times: list of meal times for vertical lines (optional)
        setpoint: target glucose for horizontal line (optional)
        figsize: figure size
    
    Returns:
        matplotlib Figure
    """
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    fig.suptitle("Glucose-Insulin Simulation Results", fontsize=14, fontweight='bold')
    
    # Convert time to hours
    t_hours = t / 60.0
    
    # Plot 1: Glucose
    ax1 = axes[0, 0]
    ax1.plot(t_hours, G, 'b-', linewidth=2, label='Glucose')
    if setpoint is not None:
        ax1.axhline(y=setpoint, color='g', linestyle='--', linewidth=1.5, label=f'Setpoint ({setpoint:.0f})')
    ax1.axhline(y=70, color='r', linestyle=':', linewidth=1, alpha=0.5, label='Hypo threshold')
    ax1.axhline(y=180, color='orange', linestyle=':', linewidth=1, alpha=0.5, label='Hyper threshold')
    if meal_times:
        for meal_t in meal_times:
            ax1.axvline(x=meal_t/60.0, color='gray', linestyle='--', linewidth=1, alpha=0.3)
    ax1.set_xlabel('Time (hours)')
    ax1.set_ylabel('Glucose (mg/dL)')
    ax1.set_title('Blood Glucose')
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc='best')
    ax1.set_ylim([0, max(300, np.max(G) * 1.1)])
    
    # Plot 2: Insulin Action
    ax2 = axes[0, 1]
    if X is not None:
        ax2.plot(t_hours, X, 'g-', linewidth=2, label='Insulin Action')
    ax2.set_xlabel('Time (hours)')
    ax2.set_ylabel('Insulin Action (1/min)')
    ax2.set_title('Insulin Action')
    ax2.grid(True, alpha=0.3)
    if X is not None:
        ax2.legend()
    
    # Plot 3: Insulin Input
    ax3 = axes[1, 0]
    if U is not None:
        ax3.plot(t_hours, U, 'r-', linewidth=2, label='Insulin Rate')
        ax3.fill_between(t_hours, 0, U, alpha=0.3)
    ax3.set_xlabel('Time (hours)')
    ax3.set_ylabel('Insulin Rate (mU/L/min)')
    ax3.set_title('Insulin Input')
    ax3.grid(True, alpha=0.3)
    if U is not None:
        ax3.legend()
    
    # Plot 4: Meal Disturbance
    ax4 = axes[1, 1]
    if D is not None:
        ax4.plot(t_hours, D, 'orange', linewidth=2, label='Meal Disturbance')
        ax4.fill_between(t_hours, 0, D, alpha=0.3, color='orange')
    if meal_times:
        for meal_t in meal_times:
            ax4.axvline(x=meal_t/60.0, color='gray', linestyle='--', linewidth=1, alpha=0.3)
    ax4.set_xlabel('Time (hours)')
    ax4.set_ylabel('Meal Disturbance (mg/dL/min)')
    ax4.set_title('Meal Glucose Appearance')
    ax4.grid(True, alpha=0.3)
    if D is not None:
        ax4.legend()
    
    plt.tight_layout()
    return fig


def plot_comparison(
    t: np.ndarray,
    G_list: List[np.ndarray],
    labels: List[str],
    meal_times: Optional[List[float]] = None,
    setpoint: Optional[float] = None,
    figsize: Tuple[float, float] = (10, 6),
) -> plt.Figure:
    """
    Plot multiple glucose traces for comparison.
    
    Args:
        t: time array (min)
        G_list: list of glucose arrays
        labels: list of labels for each trace
        meal_times: list of meal times (optional)
        setpoint: target glucose (optional)
        figsize: figure size
    
    Returns:
        matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    t_hours = t / 60.0
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(G_list)))
    for G, label, color in zip(G_list, labels, colors):
        ax.plot(t_hours, G, linewidth=2, label=label, color=color)
    
    if setpoint is not None:
        ax.axhline(y=setpoint, color='g', linestyle='--', linewidth=1.5, label=f'Setpoint ({setpoint:.0f})')
    ax.axhline(y=70, color='r', linestyle=':', linewidth=1, alpha=0.5, label='Hypo threshold')
    ax.axhline(y=180, color='orange', linestyle=':', linewidth=1, alpha=0.5, label='Hyper threshold')
    
    if meal_times:
        for meal_t in meal_times:
            ax.axvline(x=meal_t/60.0, color='gray', linestyle='--', linewidth=1, alpha=0.3)
    
    ax.set_xlabel('Time (hours)')
    ax.set_ylabel('Glucose (mg/dL)')
    ax.set_title('Glucose Comparison')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best')
    ax.set_ylim([0, max(300, max(np.max(G) for G in G_list) * 1.1)])
    
    plt.tight_layout()
    return fig

