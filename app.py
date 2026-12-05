import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="3D Honey Viscosity Simulation", layout="wide")

st.title("🍯 3D Interactive Simulation: Honey Viscosity & Pumping (Arrhenius Model)")
st.markdown(
    "**Course:** Physical Modeling of Foods (BAVA) | "
    "Drag the 3D plot with your mouse to rotate, scroll to zoom, and hover to inspect exact values."
)

# --- SIDEBAR CONTROLS ---
st.sidebar.header("1. Operating Point (Red Marker)")
T_sel = st.sidebar.slider("Temperature, T [°C]", min_value=15, max_value=65, value=35, step=1)
W_sel = st.sidebar.slider("Honey Water Content [%]", min_value=15.0, max_value=22.0, value=18.0, step=0.5)

st.sidebar.header("2. Pipe Flow Setup")
pipe_diam_cm = st.sidebar.slider("Pipe Inner Diameter [cm]", min_value=2.0, max_value=10.0, value=5.0, step=0.5)
flow_Lh = st.sidebar.slider("Flow Rate [Liters/hour]", min_value=200, max_value=3000, value=1800, step=100)

# --- COUPLED ARRHENIUS + MOISTURE MODEL ---
# Both higher temperature AND higher water content reduce honey viscosity
R = 8.314
T_ref_K = 20.0 + 273.15

def honey_viscosity(T_c, water_pct):
    # Reference viscosity at 20 °C drops exponentially with water content (15% -> ~35 Pa.s, 21% -> ~2.5 Pa.s)
    eta_20 = 35.0 * np.exp(-0.44 * (water_pct - 15.0))
    # Activation energy Ea also decreases slightly as water dilutes the sugar network
    Ea = (92.0 - 2.8 * (water_pct - 15.0)) * 1000.0
    eta_0 = eta_20 * np.exp(-Ea / (R * T_ref_K))
    return eta_0 * np.exp(Ea / (R * (T_c + 273.15)))

# Current selected point
eta_now = honey_viscosity(T_sel, W_sel)
L_pipe = 10.0
r_pipe = (pipe_diam_cm / 100.0) / 2.0
Q_m3s = (flow_Lh / 1000.0) / 3600.0
dP_now_bar = ((8.0 * eta_now * L_pipe * Q_m3s) / (np.pi * r_pipe**4)) / 1e5

# Top KPI Cards
c1, c2, c3 = st.columns(3)
c1.metric(f"Viscosity at {T_sel} °C & {W_sel}% Water", f"{eta_now:.2f} Pa·s")
c2.metric("Pipe Pressure Drop (10 m)", f"{dP_now_bar:.2f} bar")
c3.metric("Flow Regime", "Laminar (Creeping Flow)")

# --- 3D MESHGRID ---
T_grid = np.linspace(15, 65, 50)
W_grid = np.linspace(15.0, 22.0, 50)
TT, WW = np.meshgrid(T_grid, W_grid)
ETA_3D = honey_viscosity(TT, WW)
DP_3D = ((8.0 * ETA_3D * L_pipe * Q_m3s) / (np.pi * r_pipe**4)) / 1e5

col_left, col_right = st.columns(2)

# --- 3D PLOT 1: VISCOSITY SURFACE ---
with col_left:
    fig1 = go.Figure()
    fig1.add_trace(go.Surface(
        x=TT, y=WW, z=ETA_3D,
        colorscale="YlOrBr",
        colorbar=dict(title="η [Pa·s]", len=0.7),
        opacity=0.92,
        name="Viscosity Surface"
    ))
    fig1.add_trace(go.Scatter3d(
        x=[T_sel], y=[W_sel], z=[eta_now],
        mode="markers+text",
        marker=dict(size=7, color="red"),
        text=[f"  {eta_now:.2f} Pa·s"],
        textposition="top center",
        name="Selected Operating Point"
    ))
    fig1.update_layout(
        title="3D Viscosity Surface: η(Temperature, Water %)",
        scene=dict(
            xaxis_title="Temperature [°C]",
            yaxis_title="Water Content [%]",
            zaxis_title="Viscosity η [Pa·s]"
        ),
        height=540,
        margin=dict(l=0, r=0, b=0, t=40)
    )
    st.plotly_chart(fig1, use_container_width=True)

# --- 3D PLOT 2: PUMPING PRESSURE DROP SURFACE ---
with col_right:
    fig2 = go.Figure()
    fig2.add_trace(go.Surface(
        x=TT, y=WW, z=DP_3D,
        colorscale="Viridis",
        colorbar=dict(title="ΔP [bar]", len=0.7),
        opacity=0.92,
        name="Pressure Drop"
    ))
    fig2.add_trace(go.Scatter3d(
        x=[T_sel], y=[W_sel], z=[dP_now_bar],
        mode="markers+text",
        marker=dict(size=7, color="red"),
        text=[f"  {dP_now_bar:.2f} bar"],
        textposition="top center",
        name="Selected Operating Point"
    ))
    fig2.update_layout(
        title="3D Pumping Pressure Drop: ΔP(Temperature, Water %)",
        scene=dict(
            xaxis_title="Temperature [°C]",
            yaxis_title="Water Content [%]",
            zaxis_title="Pressure Drop ΔP [bar]"
        ),
        height=540,
        margin=dict(l=0, r=0, b=0, t=40)
    )
    st.plotly_chart(fig2, use_container_width=True)
