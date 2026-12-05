import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Arrhenius Honey Viscosity Simulation", layout="wide")

st.title("🍯 Simulation Case: Arrhenius Viscosity Model (Honey Thinning)")
st.markdown(
    "**Course:** Physical Modeling of Foods (BAVA) | "
    "**Model:** $\\eta(T) = \\eta_0 \\cdot \\exp\\left(\\frac{E_a}{R \\cdot T}\\right)$"
)

# --- SIDEBAR SLIDERS FOR STUDENTS ---
st.sidebar.header("1. Product & Process Controls")
T_target = st.sidebar.slider("Operating Temperature, T [°C]", min_value=15, max_value=65, value=35, step=1)
honey_type = st.sidebar.selectbox(
    "Select Food Fluid",
    [
        "Dense Flower Honey (17% water, Ea = 85 kJ/mol)",
        "High-Moisture Blossom Honey (20% water, Ea = 72 kJ/mol)",
        "Extra Virgin Olive Oil (Ea = 28 kJ/mol)"
    ]
)

st.sidebar.header("2. Pipe Pumping Parameters")
pipe_diameter_cm = st.sidebar.slider("Pipe Diameter [cm]", min_value=2.0, max_value=10.0, value=5.0, step=0.5)
flow_rate_Lh = st.sidebar.slider("Flow Rate [Liters/hour]", min_value=200, max_value=3000, value=1800, step=100)

# --- FLUID PROPERTIES ---
R = 8.314  # J/(mol*K)
T_ref_K = 20.0 + 273.15

if "Dense" in honey_type:
    Ea = 85000.0
    eta_20 = 12.0
    color = "#d97706"
elif "High-Moisture" in honey_type:
    Ea = 72000.0
    eta_20 = 4.5
    color = "#0d9488"
else:
    Ea = 28000.0
    eta_20 = 0.084
    color = "#2563eb"

eta_0 = eta_20 * np.exp(-Ea / (R * T_ref_K))

# Calculate values at user's chosen temperature
T_target_K = T_target + 273.15
eta_current = eta_0 * np.exp(Ea / (R * T_target_K))
thinning_factor = eta_20 / eta_current

# Pipe pressure drop (Hagen-Poiseuille)
L_pipe = 10.0  # 10 meters
r_pipe = (pipe_diameter_cm / 100.0) / 2.0
Q_m3s = (flow_rate_Lh / 1000.0) / 3600.0
dP_bar = ((8.0 * eta_current * L_pipe * Q_m3s) / (np.pi * r_pipe**4)) / 1e5

# --- TOP KPI METRICS ---
col1, col2, col3 = st.columns(3)
col1.metric(f"Viscosity at {T_target} °C", f"{eta_current:.3f} Pa·s", f"{thinning_factor:.1f}x thinner than at 20 °C")
col2.metric("Reference Viscosity (20 °C)", f"{eta_20:.3f} Pa·s")
col3.metric("Pumping Pressure Drop (10 m pipe)", f"{dP_bar:.2f} bar")

# --- PLOTS ---
T_C = np.linspace(15, 65, 200)
T_K = T_C + 273.15
eta_curve = eta_0 * np.exp(Ea / (R * T_K))
dP_curve = ((8.0 * eta_curve * L_pipe * Q_m3s) / (np.pi * r_pipe**4)) / 1e5

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

ax1.plot(T_C, eta_curve, color=color, linewidth=2.5, label="Arrhenius Curve")
ax1.scatter([T_target], [eta_current], color="red", s=90, zorder=5, label=f"Selected ({T_target} °C)")
ax1.set_xlabel("Temperature [°C]")
ax1.set_ylabel("Dynamic Viscosity, η [Pa·s]")
ax1.set_title("Viscosity vs. Temperature")
ax1.grid(True, alpha=0.3)
ax1.legend()

ax2.plot(T_C, dP_curve, color="#1e3a8a", linewidth=2.5, label="Pipe Pressure Drop")
ax2.scatter([T_target], [dP_bar], color="red", s=90, zorder=5, label=f"Selected ({T_target} °C)")
ax2.set_xlabel("Temperature [°C]")
ax2.set_ylabel("Pressure Drop, ΔP [bar]")
ax2.set_title("Industrial Pumping Pressure Required")
ax2.grid(True, alpha=0.3)
ax2.legend()

plt.tight_layout()
st.pyplot(fig)
