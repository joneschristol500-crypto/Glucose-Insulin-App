"""Streamlit App for Glucose-Insulin Control System"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

from src.model import ModelParams, InitialConditions
from src.control import BasalBolusController, PIDController, BasalBolusParams, PIDParams
from src.simulate import simulate
from src.metrics import compute_metrics, compute_post_meal_peaks
from src.presets import (
    healthy_patient, insulin_resistant_patient, t1d_patient, t2d_patient,
    standard_meals, high_carb_meals, low_carb_meals, single_meal,
    normal_initial, hyperglycemic_initial, hypoglycemic_initial
)
from src.plotting import plot_simulation


st.set_page_config(
    page_title="Glucose-Insulin Control Simulator",
    page_icon="🩺",
    layout="wide"
)

st.title("🩺 Glucose-Insulin Control Simulator")
st.markdown("""
A biomedical simulation tool for studying glucose-insulin dynamics and control strategies.
This app simulates blood glucose responses to meals and insulin interventions.
""")

# Sidebar controls
st.sidebar.header("Simulation Parameters")

# Patient preset
patient_preset = st.sidebar.selectbox(
    "Patient Preset",
    ["Healthy", "Insulin Resistant", "Type 1 Diabetes", "Type 2 Diabetes", "Custom"]
)

# Get patient parameters
if patient_preset == "Healthy":
    params = healthy_patient()
elif patient_preset == "Insulin Resistant":
    params = insulin_resistant_patient()
elif patient_preset == "Type 1 Diabetes":
    params = t1d_patient()
elif patient_preset == "Type 2 Diabetes":
    params = t2d_patient()
else:
    # Custom parameters
    st.sidebar.subheader("Custom Model Parameters")
    params = ModelParams(
        p1=st.sidebar.slider("p1 (Glucose effectiveness)", 0.001, 0.05, 0.01, 0.001),
        p2=st.sidebar.slider("p2 (Insulin sensitivity)", 0.001, 0.1, 0.025, 0.001),
        p3=st.sidebar.slider("p3 (Meal appearance rate)", 0.000001, 0.0001, 0.00001, 0.000001),
        n=st.sidebar.slider("n (Insulin clearance)", 0.05, 0.5, 0.15, 0.01),
        gamma=st.sidebar.slider("gamma (Insulin action delay)", 0.1, 1.0, 0.3, 0.05),
        Gb=st.sidebar.slider("Gb (Basal glucose)", 70.0, 150.0, 90.0, 5.0),
        Ib=st.sidebar.slider("Ib (Basal insulin)", 0.0, 30.0, 10.0, 1.0),
    )

# Initial conditions
ic_preset = st.sidebar.selectbox(
    "Initial Conditions",
    ["Normal", "Hyperglycemic", "Hypoglycemic", "Custom"]
)

if ic_preset == "Normal":
    ic = normal_initial()
elif ic_preset == "Hyperglycemic":
    ic = hyperglycemic_initial()
elif ic_preset == "Hypoglycemic":
    ic = hypoglycemic_initial()
else:
    ic = InitialConditions(
        G0=st.sidebar.slider("Initial Glucose", 40.0, 300.0, 90.0, 5.0),
        X0=st.sidebar.slider("Initial Insulin Action", 0.0, 1.0, 0.0, 0.01),
        I0=st.sidebar.slider("Initial Insulin", 0.0, 50.0, 10.0, 1.0),
    )

# Meal schedule
meal_preset = st.sidebar.selectbox(
    "Meal Schedule",
    ["Standard (3 meals)", "High Carb", "Low Carb", "Single Meal", "Custom"]
)

if meal_preset == "Standard (3 meals)":
    meal_schedule = standard_meals()
elif meal_preset == "High Carb":
    meal_schedule = high_carb_meals()
elif meal_preset == "Low Carb":
    meal_schedule = low_carb_meals()
elif meal_preset == "Single Meal":
    meal_schedule = single_meal()
else:
    st.sidebar.subheader("Custom Meal Schedule")
    num_meals = st.sidebar.number_input("Number of Meals", 0, 10, 3, 1)
    meal_schedule = []
    for i in range(num_meals):
        meal_time = st.sidebar.number_input(f"Meal {i+1} Time (min)", 0, 1440, 420 + i*360, 30)
        meal_carbs = st.sidebar.number_input(f"Meal {i+1} Carbs (g)", 0, 200, 50, 5)
        meal_schedule.append((meal_time, meal_carbs))

# Controller selection
controller_type = st.sidebar.selectbox(
    "Controller Type",
    ["Open-Loop", "Basal-Bolus", "PID Closed-Loop"]
)

controller = None
controller_params = {}

if controller_type == "Basal-Bolus":
    st.sidebar.subheader("Basal-Bolus Parameters")
    controller_params = {
        "basal_rate": st.sidebar.slider("Basal Rate (mU/L/min)", 0.0, 2.0, 0.5, 0.1),
        "carb_ratio": st.sidebar.slider("Carb Ratio (g/unit)", 5.0, 30.0, 15.0, 1.0),
        "correction_factor": st.sidebar.slider("Correction Factor (mg/dL/unit)", 20.0, 100.0, 50.0, 5.0),
        "target_glucose": st.sidebar.slider("Target Glucose", 80.0, 140.0, 100.0, 5.0),
    }
    bb_params = BasalBolusParams(**controller_params)
    controller = BasalBolusController(bb_params, meal_schedule)

elif controller_type == "PID Closed-Loop":
    st.sidebar.subheader("PID Parameters")
    controller_params = {
        "Kp": st.sidebar.slider("Kp (Proportional)", 0.01, 1.0, 0.1, 0.01),
        "Ki": st.sidebar.slider("Ki (Integral)", 0.001, 0.1, 0.01, 0.001),
        "Kd": st.sidebar.slider("Kd (Derivative)", 0.1, 5.0, 0.5, 0.1),
        "setpoint": st.sidebar.slider("Setpoint (mg/dL)", 80.0, 140.0, 100.0, 5.0),
        "U_max": st.sidebar.slider("Max Insulin Rate", 0.5, 5.0, 2.0, 0.1),
    }
    pid_params = PIDParams(**controller_params)
    controller = PIDController(pid_params)

# Simulation duration
duration = st.sidebar.slider("Simulation Duration (hours)", 1, 48, 24, 1) * 60.0  # Convert to minutes
dt = st.sidebar.slider("Time Step (min)", 0.1, 5.0, 1.0, 0.1)

# Run simulation button
if st.sidebar.button("Run Simulation", type="primary"):
    with st.spinner("Running simulation..."):
        try:
            t, G, X, I, U, D = simulate(
                params=params,
                initial_conditions=ic,
                duration=duration,
                dt=dt,
                meal_schedule=meal_schedule,
                controller=controller,
            )
            
            # Compute metrics
            metrics = compute_metrics(t, G)
            meal_peaks = compute_post_meal_peaks(t, G, [m[0] for m in meal_schedule])
            
            # Store in session state
            st.session_state['simulation_results'] = {
                't': t, 'G': G, 'X': X, 'I': I, 'U': U, 'D': D,
                'metrics': metrics, 'meal_peaks': meal_peaks,
                'meal_schedule': meal_schedule
            }
            
            st.success("Simulation completed successfully!")
        except Exception as e:
            st.error(f"Simulation failed: {str(e)}")

# Display results
if 'simulation_results' in st.session_state:
    results = st.session_state['simulation_results']
    t = results['t']
    G = results['G']
    X = results['X']
    I = results['I']
    U = results['U']
    D = results['D']
    metrics = results['metrics']
    meal_schedule = results['meal_schedule']
    
    # Metrics cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Time in Range (70-180)", f"{metrics['tir_70_180']:.1f}%")
    
    with col2:
        st.metric("Mean Glucose", f"{metrics['mean_glucose']:.1f} mg/dL")
    
    with col3:
        st.metric("Time Hypo (<70)", f"{metrics['time_hypo']:.1f} min")
    
    with col4:
        st.metric("Time Hyper (>180)", f"{metrics['time_hyper']:.1f} min")
    
    # Additional metrics
    with st.expander("Detailed Metrics"):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Time in Range (70-140):** {metrics['tir_70_140']:.1f}%")
            st.write(f"**Time Severe Hypo (<54):** {metrics['time_severe_hypo']:.1f} min")
            st.write(f"**Max Glucose:** {metrics['max_glucose']:.1f} mg/dL")
            st.write(f"**Min Glucose:** {metrics['min_glucose']:.1f} mg/dL")
        with col2:
            st.write(f"**Std Deviation:** {metrics['std_glucose']:.1f} mg/dL")
            st.write(f"**Coefficient of Variation:** {metrics['cv']:.1f}%")
            st.write(f"**AUC:** {metrics['auc']:.0f} mg/dL·min")
            
            if meal_schedule:
                st.write("**Post-Meal Peaks:**")
                for i, (meal_time, carbs) in enumerate(meal_schedule):
                    if i < len(results['meal_peaks']) and results['meal_peaks'][i] is not None:
                        st.write(f"  Meal {i+1} ({carbs}g): {results['meal_peaks'][i]:.1f} mg/dL")
    
    # Plot
    meal_times = [m[0] for m in meal_schedule] if meal_schedule else None
    setpoint = controller_params.get('setpoint', None) if controller_type == "PID Closed-Loop" else None
    
    fig = plot_simulation(t, G, X, I, U, D, meal_times=meal_times, setpoint=setpoint)
    st.pyplot(fig)
    
    # CSV export
    st.subheader("Export Results")
    df = pd.DataFrame({
        'time_min': t,
        'time_hours': t / 60.0,
        'glucose_mg_dL': G,
        'insulin_action_1_per_min': X,
        'insulin_mU_per_L': I,
        'insulin_rate_mU_per_L_per_min': U,
        'meal_disturbance_mg_dL_per_min': D,
    })
    
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="glucose_insulin_simulation.csv",
        mime="text/csv"
    )
    
    # Display data table
    with st.expander("View Data Table"):
        st.dataframe(df.head(100))  # Show first 100 rows

else:
    st.info("👈 Configure simulation parameters in the sidebar and click 'Run Simulation' to start.")
    
    # Show example meal schedule
    st.subheader("Example Meal Schedule")
    example_df = pd.DataFrame(
        standard_meals(),
        columns=["Time (min)", "Carbs (g)"]
    )
    example_df["Time (hours)"] = example_df["Time (min)"] / 60.0
    st.dataframe(example_df[["Time (hours)", "Time (min)", "Carbs (g)"]])

