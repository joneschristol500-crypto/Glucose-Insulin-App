# Glucose-Insulin Control System

A biomedical simulation tool for studying glucose-insulin dynamics and control strategies. This project combines a production-ready Streamlit application with research-oriented Jupyter notebooks for comprehensive analysis of glucose control systems.

## Features

- **Dynamical Model**: Minimal glucose-insulin ODE system with meal disturbance modeling
- **Control Strategies**: 
  - Open-loop (baseline)
  - Basal-bolus insulin therapy
  - PID closed-loop control
- **Clinical Metrics**: Time in Range (TIR), hypoglycemia/hyperglycemia analysis, glucose variability
- **Patient Presets**: Healthy, insulin-resistant, Type 1 Diabetes, Type 2 Diabetes
- **Interactive UI**: Streamlit app with real-time simulation and parameter tuning
- **Research Notebooks**: Jupyter notebooks for model validation, sensitivity analysis, and robustness studies

## Project Structure

```
gluco-control/
├── app.py                      # Streamlit UI application
├── src/
│   ├── __init__.py
│   ├── model.py                # ODE model + meal model
│   ├── control.py              # Controller logic (PID / basal-bolus)
│   ├── simulate.py             # Simulation runner utilities
│   ├── metrics.py              # TIR, mean glucose, hypo/hyper counts
│   ├── presets.py              # Patient presets + meal presets
│   └── plotting.py            # Plotting helpers (matplotlib)
├── notebooks/
│   ├── 00_model_sanity.ipynb
│   ├── 01_open_loop_meals.ipynb
│   ├── 02_closed_loop_pid.ipynb
│   └── 03_sensitivity_sweeps.ipynb
├── tests/
│   ├── test_model.py
│   └── test_control.py
├── exports/                    # Generated CSVs (gitignored)
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd "Glucose-Insulin App"
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Streamlit Application

Run the interactive web application:

```bash
streamlit run app.py
```

The app will open in your browser. Use the sidebar to:
- Select patient presets or customize parameters
- Choose meal schedules
- Select control strategy (open-loop, basal-bolus, or PID)
- Tune controller parameters
- Run simulations and view results
- Export data as CSV

### Jupyter Notebooks

The notebooks provide research-oriented analysis:

1. **00_model_sanity.ipynb**: Validates model behavior with single meal response
2. **01_open_loop_meals.ipynb**: Explores glucose responses without insulin control
3. **02_closed_loop_pid.ipynb**: Compares open-loop vs PID control
4. **03_sensitivity_sweeps.ipynb**: Parameter sensitivity and robustness analysis

To run notebooks:

```bash
jupyter notebook notebooks/
```

Or use JupyterLab:

```bash
jupyter lab notebooks/
```

### Python API

Use the core library directly in your own scripts:

```python
from src.model import ModelParams, InitialConditions
from src.simulate import simulate
from src.control import PIDController, PIDParams
from src.presets import healthy_patient, standard_meals, normal_initial
from src.metrics import compute_metrics

# Set up simulation
params = healthy_patient()
ic = normal_initial()
meal_schedule = standard_meals()

# Create PID controller
pid_params = PIDParams(setpoint=100.0, Kp=0.1, Ki=0.01, Kd=0.5)
controller = PIDController(pid_params)

# Run simulation
t, G, X, I, U, D = simulate(
    params=params,
    initial_conditions=ic,
    duration=1440.0,  # 24 hours
    dt=1.0,
    meal_schedule=meal_schedule,
    controller=controller,
)

# Compute metrics
metrics = compute_metrics(t, G)
print(f"Time in Range: {metrics['tir_70_180']:.1f}%")
```

## Model Description

### State Variables

- **G(t)**: Blood glucose concentration (mg/dL)
- **X(t)**: Insulin action (1/min) - represents the effect of insulin on glucose uptake
- **I(t)**: Plasma insulin concentration (mU/L)

### Dynamics

The model uses a minimal glucose-insulin dynamical system:

```
dG/dt = -p1*G - X*G + p3*D(t) + p1*Gb
dX/dt = -gamma*X + p2*(I - Ib)
dI/dt = -n*I + U(t)
```

Where:
- **D(t)**: Meal glucose appearance rate (mg/dL/min)
- **U(t)**: Insulin infusion rate (mU/L/min)
- **p1**: Glucose effectiveness (1/min)
- **p2**: Insulin sensitivity (1/min per mU/L)
- **p3**: Meal appearance rate constant
- **n**: Insulin clearance rate (1/min)
- **gamma**: Insulin action delay parameter (1/min)
- **Gb, Ib**: Basal glucose and insulin levels

### Meal Model

Meals are modeled as exponential absorption curves:
- Each meal contributes glucose appearance starting after a delay
- Absorption follows exponential decay
- Total glucose appearance integrates to meal carbohydrate content

## Control Strategies

### Open-Loop

No insulin intervention. Useful for:
- Baseline comparison
- Understanding natural glucose dynamics
- Validating model behavior

### Basal-Bolus

Scheduled insulin therapy:
- **Basal rate**: Continuous background insulin
- **Meal bolus**: Pre-meal insulin based on carbohydrate content and correction factor
- Parameters: basal rate, carb ratio, correction factor, target glucose

### PID Closed-Loop

Proportional-Integral-Derivative controller:
- Continuously adjusts insulin based on glucose error
- Safety constraints: no negative insulin, maximum rate limit
- Anti-windup protection for integral term
- Parameters: Kp, Ki, Kd, setpoint, U_max

## Clinical Metrics

- **Time in Range (TIR)**: Percentage of time glucose is within target range (70-180 mg/dL)
- **Time Hypoglycemic**: Minutes below 70 mg/dL
- **Time Hyperglycemic**: Minutes above 180 mg/dL
- **Mean Glucose**: Average glucose concentration
- **Coefficient of Variation (CV)**: Glucose variability measure
- **Post-Meal Peaks**: Maximum glucose after each meal

## Testing

Run the test suite:

```bash
pytest
```

Or with coverage:

```bash
pytest --cov=src tests/
```

## Engineering Assumptions & Limitations

### Model Assumptions

1. **Lumped Compartment Model**: 
   - Single-compartment glucose dynamics (no spatial distribution)
   - Single-compartment insulin kinetics
   - Does not model liver, muscle, or adipose tissue separately

2. **Simplified Insulin Kinetics**:
   - First-order insulin clearance
   - Single insulin action compartment
   - Does not model subcutaneous insulin absorption delays

3. **Meal Model**:
   - Synthetic meal absorption curves (no real patient data)
   - Exponential absorption model (simplified)
   - No individual variation in meal absorption rates

4. **No Exercise or Stress**:
   - Model does not include exercise effects
   - No stress hormone effects (cortisol, epinephrine)
   - No circadian rhythms or sleep effects

5. **Deterministic**:
   - No process noise or measurement noise
   - No inter-individual variability in parameters
   - Deterministic meal timing and content

### Controller Limitations

1. **PID Controller**:
   - Simple PID may not be optimal for glucose control
   - No meal announcement or feedforward control
   - Fixed gains (no adaptive tuning)

2. **Safety Constraints**:
   - Basic clamping (no sophisticated safety algorithms)
   - No prediction-based safety checks
   - No hypoglycemia prediction or prevention

3. **No Sensor Delays**:
   - Assumes perfect, instantaneous glucose measurement
   - No CGM delay modeling
   - No sensor noise

### Clinical Limitations

1. **Not for Clinical Use**:
   - This is a research/educational tool
   - Not validated against clinical data
   - Not FDA-approved or intended for medical decision-making

2. **Simplified Patient Types**:
   - Presets are illustrative, not personalized
   - Real patients have complex, time-varying parameters
   - No comorbidities or complications modeled

3. **No Adverse Events**:
   - No severe hypoglycemia modeling
   - No DKA (diabetic ketoacidosis) modeling
   - No long-term complications

### Data Limitations

1. **No Real Patient Data**:
   - All simulations are synthetic
   - Parameters are literature-based estimates
   - No validation against clinical datasets

2. **No Hardware Integration**:
   - No CGM or insulin pump interfaces
   - No real-time data acquisition
   - Simulation-only

## Future Enhancements

Potential improvements for research/educational purposes:

- [ ] Model predictive control (MPC) algorithm
- [ ] Exercise and stress modeling
- [ ] Subcutaneous insulin absorption delays
- [ ] CGM sensor delay and noise modeling
- [ ] Multi-compartment glucose-insulin models
- [ ] Adaptive parameter estimation
- [ ] Meal detection algorithms
- [ ] Hypoglycemia prediction and prevention

## Contributing

This is an educational/research project. Contributions welcome for:
- Model improvements
- Additional control algorithms
- New patient presets
- Documentation improvements
- Test coverage

## License

[Specify your license here]

## References

- Minimal model based on Bergman's minimal model of glucose-insulin dynamics
- Clinical metrics based on consensus guidelines for diabetes management
- Control strategies inspired by artificial pancreas research

## Acknowledgments

Built for biomedical engineering education and research applications. Designed to demonstrate systems biology, control theory, and biomedical simulation principles.

