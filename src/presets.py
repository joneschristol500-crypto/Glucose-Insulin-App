"""Patient and Meal Presets"""

from dataclasses import dataclass
from .model import ModelParams, InitialConditions


# Patient Presets
def healthy_patient() -> ModelParams:
    """Healthy patient parameters"""
    return ModelParams(
        p1=0.01,
        p2=0.025,
        p3=0.00001,
        n=0.15,
        gamma=0.3,
        Gb=90.0,
        Ib=10.0,
        meal_absorption_rate=0.05,
        meal_delay=15.0,
    )


def insulin_resistant_patient() -> ModelParams:
    """Insulin resistant patient (reduced insulin sensitivity)"""
    return ModelParams(
        p1=0.01,
        p2=0.010,  # Reduced insulin sensitivity
        p3=0.00001,
        n=0.15,
        gamma=0.3,
        Gb=100.0,  # Slightly elevated basal
        Ib=15.0,  # Higher basal insulin
        meal_absorption_rate=0.05,
        meal_delay=15.0,
    )


def t1d_patient() -> ModelParams:
    """Type 1 Diabetes patient (no endogenous insulin)"""
    return ModelParams(
        p1=0.01,
        p2=0.025,
        p3=0.00001,
        n=0.20,  # Faster insulin clearance (exogenous)
        gamma=0.3,
        Gb=120.0,  # Elevated basal glucose
        Ib=0.0,  # No endogenous insulin
        meal_absorption_rate=0.05,
        meal_delay=15.0,
    )


def t2d_patient() -> ModelParams:
    """Type 2 Diabetes patient (insulin resistance + reduced beta cell function)"""
    return ModelParams(
        p1=0.008,  # Reduced glucose effectiveness
        p2=0.012,  # Reduced insulin sensitivity
        p3=0.00001,
        n=0.12,  # Slower insulin clearance
        gamma=0.25,  # Slower insulin action
        Gb=130.0,  # Elevated basal glucose
        Ib=20.0,  # Higher basal insulin (compensatory)
        meal_absorption_rate=0.05,
        meal_delay=20.0,  # Slightly delayed absorption
    )


# Meal Presets
def standard_meals() -> list:
    """Standard 3-meal schedule"""
    return [
        (420, 60),   # Breakfast at 7:00 (7*60 = 420 min)
        (780, 75),   # Lunch at 13:00 (13*60 = 780 min)
        (1140, 50),  # Dinner at 19:00 (19*60 = 1140 min)
    ]


def high_carb_meals() -> list:
    """High carbohydrate meal schedule"""
    return [
        (420, 90),   # Large breakfast
        (780, 100),  # Large lunch
        (1140, 80),  # Large dinner
    ]


def low_carb_meals() -> list:
    """Low carbohydrate meal schedule"""
    return [
        (420, 30),   # Small breakfast
        (780, 40),   # Small lunch
        (1140, 35),  # Small dinner
    ]


def single_meal() -> list:
    """Single meal for testing"""
    return [
        (30, 50),  # Single meal at 30 minutes
    ]


def continuous_glucose_challenge() -> list:
    """Multiple small meals throughout the day"""
    return [
        (180, 20),   # 3:00
        (420, 40),   # 7:00
        (600, 30),   # 10:00
        (780, 50),   # 13:00
        (960, 25),   # 16:00
        (1140, 45),  # 19:00
        (1320, 20),  # 22:00
    ]


# Initial Condition Presets
def normal_initial() -> InitialConditions:
    """Normal initial conditions"""
    return InitialConditions(G0=90.0, X0=0.0, I0=10.0)


def hyperglycemic_initial() -> InitialConditions:
    """Hyperglycemic initial conditions"""
    return InitialConditions(G0=180.0, X0=0.0, I0=10.0)


def hypoglycemic_initial() -> InitialConditions:
    """Hypoglycemic initial conditions"""
    return InitialConditions(G0=60.0, X0=0.0, I0=10.0)

