"""Streamlit interface for the power systems toolkit.

Two field calculators on one page: three-phase power factor correction and
off-grid PV/battery sizing. Every figure carries its formula and the
substituted numbers so the result can be checked and signed off.
"""

from __future__ import annotations

import streamlit as st

from calculations import (
    InputError,
    PowerFactorResult,
    SolarResult,
    power_factor_correction,
    solar_pv_battery_sizing,
)

st.set_page_config(
    page_title="Power systems toolkit",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
:root {
  --bg:#F1F5F7;
  --surface:#FFFFFF;
  --sunken:#E7EEF1;
  --ink:#0E1A21;
  --muted:#4C5C65;
  --line:#CBD7DC;
  --accent:#0F6B5C;
  --accent-deep:#0A4C42;
  --accent-soft:#D9EBE6;
  --danger:#94310F;
  --danger-soft:#FBE9DE;
  --mono:"JetBrains Mono","IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --r:4px;
  --r-pill:999px;
  --shadow:0 1px 0 rgba(14,26,33,.05), 0 10px 28px -22px rgba(14,26,33,.45);
}
.stApp, [data-testid="stAppViewContainer"] { background: var(--bg); }
[data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"],
[data-testid="stWidgetLabel"], input, textarea, button, select {
  font-family: var(--mono);
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stToolbar"] {
  display: none !important;
}
.block-container { max-width: 1180px; padding: 1.5rem 1.5rem 4rem; }

/* ---- masthead ---- */
.topbar {
  display:flex; justify-content:space-between; align-items:center; gap:16px;
  border-bottom:1px solid var(--line); padding-bottom:10px;
  font-size:10.5px; letter-spacing:.16em; text-transform:uppercase; color:var(--muted);
}
.topbar .brand { color:var(--ink); display:flex; align-items:center; gap:9px; }
.topbar .brand i {
  width:9px; height:9px; background:var(--accent); display:inline-block; border-radius:2px;
}
.hero { display:grid; grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);
  gap:20px 40px; align-items:end; margin:28px 0 8px; }
.eyebrow { font-size:10.5px; letter-spacing:.18em; color:var(--accent); text-transform:uppercase; margin:0 0 10px; }
.headline { font-size:clamp(1.85rem,4vw,2.85rem); line-height:1.06; letter-spacing:-.03em;
  font-weight:600; color:var(--ink); margin:0; max-width:24ch; }
.hero-copy { font-size:13.5px; line-height:1.6; color:var(--muted); margin:0; max-width:46ch; }

/* ---- tabs ---- */
div[data-baseweb="tab-list"] { gap:6px; border-bottom:1px solid var(--line); margin-top:20px; }
button[data-baseweb="tab"] {
  padding:12px 16px; font-size:11.5px; letter-spacing:.1em; text-transform:uppercase;
  color:var(--muted); background:transparent; border-radius:var(--r) var(--r) 0 0;
}
button[data-baseweb="tab"]:hover { color:var(--ink); background:var(--sunken); }
button[data-baseweb="tab"][aria-selected="true"] { color:var(--accent) !important; }
div[data-baseweb="tab-highlight"] { background:var(--accent); height:2px; }
div[data-baseweb="tab-border"] { background:transparent; }

/* ---- section + input panel ---- */
.section-label {
  display:flex; gap:8px; align-items:center; margin:6px 0 8px;
  font-size:10.5px; letter-spacing:.12em; text-transform:uppercase; color:var(--muted);
}
.section-num { color:var(--accent); border:1px solid var(--accent); padding:1px 5px;
  border-radius:2px; font-size:10px; letter-spacing:.06em; }
[data-testid="stVerticalBlockBorderWrapper"] {
  border:1px solid var(--line) !important; border-radius:var(--r) !important;
  background:var(--surface); box-shadow:var(--shadow);
}
.panel-head { font-size:10px; letter-spacing:.16em; text-transform:uppercase;
  color:var(--accent-deep); margin:2px 0 6px; }
[data-testid="stWidgetLabel"] p { font-size:11px; letter-spacing:.08em;
  text-transform:uppercase; color:var(--muted); }

/* ---- widgets ---- */
[data-baseweb="input"] { background:var(--surface) !important; border:1px solid var(--line) !important;
  border-radius:var(--r) !important; }
[data-baseweb="input"]:focus-within { border-color:var(--accent) !important;
  box-shadow:0 0 0 2px var(--accent-soft); }
[data-testid="stNumberInput"] input { height:44px; font-size:14px;
  font-variant-numeric:tabular-nums; color:var(--ink); }
[data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] {
  background:var(--sunken) !important; color:var(--muted) !important; }
[data-testid="stNumberInputStepUp"]:hover, [data-testid="stNumberInputStepDown"]:hover {
  color:var(--accent) !important; }
[data-baseweb="select"] > div { background:var(--surface) !important; border:1px solid var(--line) !important;
  border-radius:var(--r) !important; min-height:44px; }
[data-baseweb="select"] > div:focus-within { border-color:var(--accent) !important;
  box-shadow:0 0 0 2px var(--accent-soft); }
[role="radiogroup"] { gap:8px; }
[role="radiogroup"] label { background:var(--surface); border:1px solid var(--line);
  border-radius:var(--r); padding:8px 14px; min-height:44px; }
[role="radiogroup"] label:has(input:checked) { border-color:var(--accent); background:var(--accent-soft); }
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] { border-color:var(--accent); }
[data-testid="stSliderThumbValue"] { color:var(--accent-deep) !important;
  background:var(--accent-soft) !important; font-weight:600; font-size:11px; }
[data-testid="stSlider"] div[data-testid="stTickBar"] { font-size:10px; color:var(--muted); }
button:focus-visible, [role="tab"]:focus-visible, [role="radio"]:focus-visible,
input:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }

/* ---- readout ---- */
.readout { background:var(--surface); border:1px solid var(--line); border-radius:var(--r);
  box-shadow:var(--shadow); padding:clamp(18px,3vw,26px); }
.readout-head { display:flex; justify-content:space-between; align-items:center; gap:12px;
  font-size:10px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted);
  flex-wrap:wrap; padding-bottom:12px; border-bottom:1px solid var(--line); }
.tag { border:1px solid var(--line); border-radius:var(--r-pill); padding:3px 9px; color:var(--ink); }
.hero { display:block; margin:0; }
.hero-value { display:block; font-size:clamp(2.5rem,6vw,3.9rem); line-height:1;
  letter-spacing:-.04em; font-weight:600; color:var(--ink); margin:18px 0 6px;
  font-variant-numeric:tabular-nums; animation:rise .4s ease-out both; }
.hero-value .hero-unit { font-size:clamp(.9rem,2.2vw,1.15rem); letter-spacing:.02em;
  color:var(--accent); margin-left:10px; font-weight:500; }
.hero-label { font-size:11.5px; letter-spacing:.08em; text-transform:uppercase;
  color:var(--muted); margin:0; }
.delta { display:inline-block; margin-top:12px; border:1px solid var(--accent);
  color:var(--accent-deep); background:var(--accent-soft); border-radius:var(--r);
  padding:4px 8px; font-size:11px; letter-spacing:.06em; }

.hero-split { display:grid; grid-template-columns:1fr 1fr; gap:20px; }
.hero-split .hero-value { font-size:clamp(1.9rem,4.4vw,2.8rem); }

.compare { margin-top:22px; padding-top:16px; border-top:1px dashed var(--line); }
.compare-row { display:grid; grid-template-columns:150px minmax(0,1fr) 92px;
  align-items:center; gap:12px; margin-bottom:9px; }
.compare-label { font-size:10px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); }
.bar-track { height:12px; background:var(--sunken); border-radius:2px; overflow:hidden; }
.bar { display:block; height:100%; transform-origin:left center; animation:sweep .55s ease-out both; }
.bar.before { background:#9FB2BA; }
.bar.after { background:var(--accent); }
.compare-value { text-align:right; font-size:13px; font-variant-numeric:tabular-nums; color:var(--ink); }
.compare-note { font-size:11.5px; line-height:1.55; color:var(--muted); margin:10px 0 0; }
.compare-note strong { color:var(--accent-deep); }

.tile-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1px;
  background:var(--line); border:1px solid var(--line); border-radius:var(--r);
  overflow:hidden; margin-top:20px; }
.tile { background:var(--surface); padding:12px 14px; display:flex; flex-direction:column; gap:4px; }
.tile-label { font-size:9.5px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); }
.tile-value { font-size:1.22rem; font-variant-numeric:tabular-nums; color:var(--ink); letter-spacing:-.01em; }
.tile-unit { font-size:10.5px; color:var(--muted); margin-left:4px; letter-spacing:.02em; }
.tile-note { font-size:10px; color:var(--muted); line-height:1.4; }

/* ---- formulas ---- */
.formulas { margin-top:20px; padding-top:14px; border-top:1px solid var(--line); }
.formula-title { font-size:10px; letter-spacing:.14em; text-transform:uppercase;
  color:var(--muted); margin:0 0 8px; }
.formula { display:grid; grid-template-columns:112px minmax(0,1fr); gap:4px 12px;
  padding:8px 0 8px 10px; border-left:2px solid var(--accent-soft); margin-bottom:6px; }
.formula-label { font-size:9.5px; letter-spacing:.1em; text-transform:uppercase;
  color:var(--accent-deep); padding-top:2px; }
.formula code { font-size:12px; color:var(--ink); white-space:pre-wrap; word-break:break-word; }
.formula code.sub { color:var(--muted); font-size:11.5px; }

/* ---- notices ---- */
.notice { border-radius:var(--r); padding:16px 18px; border:1px solid; }
.notice.error { background:var(--danger-soft); border-color:#E5C3AE; }
.notice-tag { font-size:10px; letter-spacing:.12em; text-transform:uppercase;
  color:var(--danger); }
.notice p { margin:8px 0 0; font-size:13px; line-height:1.55; color:var(--ink); }
.notice .notice-hint { color:var(--muted); font-size:11.5px; }

.assumption { font-size:11px; line-height:1.6; color:var(--muted); margin:10px 2px 0; }
.footer { margin-top:2.5rem; border-top:1px solid var(--line); padding-top:14px;
  display:flex; justify-content:space-between; gap:24px;
  font-size:11px; line-height:1.6; color:var(--muted); }

@keyframes sweep { from { transform:scaleX(0); } to { transform:scaleX(1); } }
@keyframes rise { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }

@media (max-width:900px) {
  .hero { grid-template-columns:1fr; gap:14px; }
  .hero-copy { max-width:60ch; }
}
@media (max-width:640px) {
  .block-container { padding:1rem 1rem 3rem; }
  .topbar { font-size:10px; letter-spacing:.1em; }
  .hero-split { grid-template-columns:1fr; gap:14px; }
  .tile-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .compare-row { grid-template-columns:1fr auto; gap:6px 10px; }
  .compare-row .bar-track { grid-column:1 / -1; order:3; }
  .compare-label { order:1; }
  .compare-value { order:2; }
  .formula { grid-template-columns:1fr; }
  .footer { flex-direction:column; gap:8px; }
  button[data-baseweb="tab"] { padding:10px 10px; font-size:10.5px; letter-spacing:.06em; }
}
@media (prefers-reduced-motion: reduce) {
  .bar, .hero-value { animation:none !important; transition:none !important; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


def num(value: float, digits: int = 1) -> str:
    return f"{value:,.{digits}f}"


def section_label(number: str, title: str) -> None:
    st.markdown(
        f'<p class="section-label"><span class="section-num">{number}</span>{title}</p>',
        unsafe_allow_html=True,
    )


def tile(label: str, value: str, unit: str = "", note: str = "") -> str:
    unit_html = f'<span class="tile-unit">{unit}</span>' if unit else ""
    note_html = f'<span class="tile-note">{note}</span>' if note else ""
    return (
        f'<div class="tile"><span class="tile-label">{label}</span>'
        f'<span class="tile-value">{value}{unit_html}</span>{note_html}</div>'
    )


def formula(label: str, expression: str, substitution: str) -> str:
    return (
        f'<div class="formula"><span class="formula-label">{label}</span>'
        f"<code>{expression}</code><code class=\"sub\">{substitution}</code></div>"
    )


def render_power_factor(r: PowerFactorResult) -> None:
    after_width = r.current_after_a / r.current_before_a * 100
    st.markdown(
        f"""
<div class="readout">
  <div class="readout-head">
    <span>Readout / capacitor bank</span>
    <span class="tag">3-phase · {num(r.voltage_v, 0)} V · {num(r.frequency_hz, 0)} Hz</span>
  </div>
  <div class="hero">
    <span class="hero-value">{num(r.capacitor_kvar)}<span class="hero-unit">kVAR</span></span>
    <p class="hero-label">Capacitor bank rating required</p>
    <span class="delta">PF {r.pf_initial:.2f} → {r.pf_target:.2f}</span>
  </div>
  <div class="compare">
    <div class="compare-row">
      <span class="compare-label">Line current before</span>
      <div class="bar-track"><span class="bar before" style="width:100%"></span></div>
      <span class="compare-value">{num(r.current_before_a)} A</span>
    </div>
    <div class="compare-row">
      <span class="compare-label">After correction</span>
      <div class="bar-track"><span class="bar after" style="width:{after_width:.1f}%"></span></div>
      <span class="compare-value">{num(r.current_after_a)} A</span>
    </div>
    <p class="compare-note">Line current falls by <strong>{num(r.current_reduction_a)} A</strong>
      ({num(r.current_reduction_pct)}%) at {num(r.voltage_v, 0)} V line-to-line.</p>
  </div>
  <div class="tile-grid">
    {tile("Apparent power before", num(r.apparent_before_kva), "kVA")}
    {tile("Apparent power after", num(r.apparent_after_kva), "kVA")}
    {tile("Capacitor current", num(r.capacitor_current_a), "A")}
    {tile("Star bank", num(r.capacitance_star_uf, 0), "µF", "per phase")}
    {tile("Delta bank", num(r.capacitance_delta_uf, 0), "µF", "per phase")}
    {tile("Current reduction", num(r.current_reduction_pct), "%")}
  </div>
  <div class="formulas">
    <p class="formula-title">Formulas used</p>
    {formula(
        "Capacitor kVAR",
        "Qc = P × (tan φ₁ − tan φ₂)",
        f"Qc = {num(r.real_power_kw)} × ({num(r.reactive_before_kvar / r.real_power_kw, 4)}"
        f" − {num(r.reactive_after_kvar / r.real_power_kw, 4)}) = {num(r.capacitor_kvar)} kVAR",
    )}
    {formula(
        "Line current",
        "I = P × 1000 / (√3 × V × pf)",
        f"I = {num(r.real_power_kw * 1000, 0)} / (1.7321 × {num(r.voltage_v, 0)}"
        f" × {r.pf_initial:.2f}) = {num(r.current_before_a)} A before,"
        f" {num(r.current_after_a)} A after",
    )}
    {formula(
        "Capacitance",
        "C★ = Qc / (ω V²)   ·   C△ = Qc / (3 ω V²)",
        f"ω = 2π × {num(r.frequency_hz, 0)} rad/s → {num(r.capacitance_star_uf, 0)} µF per phase"
        f" in star, {num(r.capacitance_delta_uf, 0)} µF per phase in delta",
    )}
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_solar(r: SolarResult) -> None:
    load_width = min(100.0, r.daily_energy_kwh / r.daily_yield_kwh * 100)
    st.markdown(
        f"""
<div class="readout">
  <div class="readout-head">
    <span>Readout / off-grid system</span>
    <span class="tag">{num(r.battery_voltage_v, 0)} V DC · {num(r.autonomy_days, 0)} day autonomy</span>
  </div>
  <div class="hero-split">
    <div>
      <span class="hero-value">{num(r.array_wp, 0)}<span class="hero-unit">Wp</span></span>
      <p class="hero-label">PV array required</p>
    </div>
    <div>
      <span class="hero-value">{num(r.battery_ah_required, 0)}<span class="hero-unit">Ah</span></span>
      <p class="hero-label">Battery bank at {num(r.battery_voltage_v, 0)} V</p>
    </div>
  </div>
  <div class="compare">
    <div class="compare-row">
      <span class="compare-label">Daily load</span>
      <div class="bar-track"><span class="bar before" style="width:{load_width:.1f}%"></span></div>
      <span class="compare-value">{num(r.daily_energy_kwh, 2)} kWh</span>
    </div>
    <div class="compare-row">
      <span class="compare-label">Installed yield</span>
      <div class="bar-track"><span class="bar after" style="width:100%"></span></div>
      <span class="compare-value">{num(r.daily_yield_kwh, 2)} kWh</span>
    </div>
    <p class="compare-note">With {r.panel_count} × {num(r.panel_wp, 0)} Wp panels the array delivers
      <strong>{num(r.daily_yield_kwh, 2)} kWh/day</strong> against a {num(r.daily_energy_kwh, 2)} kWh load
      at {num(r.peak_sun_hours, 1)} peak sun hours.</p>
  </div>
  <div class="tile-grid">
    {tile("Panels", str(r.panel_count), "", f"{num(r.panel_wp, 0)} Wp each")}
    {tile("Installed array", num(r.installed_array_wp / 1000, 2), "kWp",
          f"+{num(r.array_oversize_pct)}% over minimum")}
    {tile("Bank configuration", f"{r.battery_series_count}S × {r.battery_parallel_count}P", "",
          f"{num(r.battery_ah_installed, 0)} Ah installed")}
    {tile("Installed storage", num(r.battery_installed_kwh, 1), "kWh",
          f"{num(r.battery_required_kwh, 1)} kWh required")}
    {tile("Usable storage", num(r.battery_usable_kwh, 1), "kWh",
          f"at {num(r.depth_of_discharge * 100, 0)}% depth of discharge")}
    {tile("Total batteries", str(r.battery_total_count), "",
          f"{num(r.battery_module_ah, 0)} Ah · {num(r.battery_module_voltage_v, 0)} V each")}
  </div>
  <div class="formulas">
    <p class="formula-title">Formulas used</p>
    {formula(
        "PV array",
        "P_array = E_daily × 1000 / (PSH × η)",
        f"η = 1 − {num((1 - r.system_efficiency) * 100, 0)}% = {r.system_efficiency:.2f} → "
        f"{num(r.daily_energy_kwh, 1)} × 1000 / ({num(r.peak_sun_hours, 1)} × "
        f"{r.system_efficiency:.2f}) = {num(r.array_wp, 0)} Wp",
    )}
    {formula(
        "Battery bank",
        "E_bank = E_daily × autonomy / (η × DoD)",
        f"E_bank = {num(r.daily_energy_kwh, 1)} × {num(r.autonomy_days, 0)} / "
        f"({r.system_efficiency:.2f} × {r.depth_of_discharge:.2f}) = "
        f"{num(r.battery_required_kwh, 1)} kWh",
    )}
    {formula(
        "Bank current",
        "Ah = E_bank × 1000 / V_bank",
        f"Ah = {num(r.battery_required_kwh, 1)} × 1000 / {num(r.battery_voltage_v, 0)} = "
        f"{num(r.battery_ah_required, 0)} Ah, built as {r.battery_series_count} series × "
        f"{r.battery_parallel_count} parallel modules",
    )}
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_pf_error(message: str) -> None:
    st.markdown(
        f"""
<div class="notice error">
  <span class="notice-tag">Inputs out of range</span>
  <p>{message}</p>
  <p class="notice-hint">Raise the target power factor above the existing value and the
    bank recalculates on the next keystroke.</p>
</div>
""",
        unsafe_allow_html=True,
    )


def render_solar_error(message: str) -> None:
    st.markdown(
        f"""
<div class="notice error">
  <span class="notice-tag">Inputs out of range</span>
  <p>{message}</p>
  <p class="notice-hint">Adjust the load, sun hours or battery settings and the system resizes.</p>
</div>
""",
        unsafe_allow_html=True,
    )


st.markdown(
    """
<div class="topbar">
  <span class="brand"><i></i>Power systems toolkit</span>
  <span>Sizing station · rev 1.0</span>
</div>
<div class="hero">
  <div>
    <p class="eyebrow">Three-phase · off-grid</p>
    <h1 class="headline">Correct the power factor. Size the array. Read both in one screen.</h1>
  </div>
  <p class="hero-copy">Enter kW, existing power factor and target power factor to get required
    kVAR and the drop in line current. Switch tabs for off-grid PV sizing from daily kWh and peak
    sun hours. Every result shows its formula.</p>
</div>
""",
    unsafe_allow_html=True,
)

tab_pf, tab_solar = st.tabs(["01 · Power factor", "02 · Off-grid PV"])

with tab_pf:
    input_col, result_col = st.columns([0.85, 1.15], gap="large")

    with input_col:
        section_label("01", "Load and targets")
        with st.container(border=True):
            st.markdown('<p class="panel-head">Three-phase load</p>', unsafe_allow_html=True)
            real_power = st.number_input(
                "Real power P (kW)", min_value=1.0, max_value=100000.0, value=500.0,
                step=25.0, format="%.0f", key="pf_power",
            )
            voltage = st.number_input(
                "Line voltage V (V)", min_value=100.0, max_value=33000.0, value=400.0,
                step=10.0, format="%.0f", key="pf_voltage",
            )
            pf_col_a, pf_col_b = st.columns(2)
            pf_initial = pf_col_a.number_input(
                "Existing PF", min_value=0.30, max_value=0.99, value=0.75,
                step=0.01, format="%.2f", key="pf_initial",
            )
            pf_target = pf_col_b.number_input(
                "Target PF", min_value=0.50, max_value=1.00, value=0.95,
                step=0.01, format="%.2f", key="pf_target",
            )
            frequency = st.radio(
                "Supply frequency", options=[50, 60], horizontal=True,
                format_func=lambda hz: f"{hz} Hz", key="pf_frequency",
            )
        st.markdown(
            '<p class="assumption">Assumes a balanced three-phase load at constant kW. '
            "Capacitance is the theoretical bank value: specify capacitors for at least "
            "1.1 × line voltage and check detuning where harmonics are present.</p>",
            unsafe_allow_html=True,
        )

    with result_col:
        section_label("02", "Readout")
        try:
            pf_result = power_factor_correction(
                real_power_kw=real_power,
                voltage_v=voltage,
                pf_initial=pf_initial,
                pf_target=pf_target,
                frequency_hz=float(frequency),
            )
        except InputError as exc:
            render_pf_error(str(exc))
        else:
            render_power_factor(pf_result)

with tab_solar:
    input_col, result_col = st.columns([0.85, 1.15], gap="large")

    with input_col:
        section_label("01", "Load and site")
        with st.container(border=True):
            st.markdown('<p class="panel-head">Off-grid demand</p>', unsafe_allow_html=True)
            daily_energy = st.number_input(
                "Daily energy E (kWh/day)", min_value=0.5, max_value=5000.0,
                value=12.0, step=0.5, format="%.1f", key="pv_daily",
            )
            site_col_a, site_col_b = st.columns(2)
            sun_hours = site_col_a.number_input(
                "Peak sun hours (h/day)", min_value=1.0, max_value=8.0, value=4.5,
                step=0.1, format="%.1f", key="pv_sun",
            )
            autonomy = site_col_b.number_input(
                "Autonomy (days)", min_value=1.0, max_value=10.0, value=2.0,
                step=1.0, format="%.0f", key="pv_autonomy",
            )
            losses = st.slider(
                "System losses (%)", min_value=5, max_value=40, value=25, step=1,
                key="pv_losses",
            )
            dod_pct = st.slider(
                "Depth of discharge (%)", min_value=50, max_value=90, value=80,
                step=5, key="pv_dod",
            )
            battery_voltage = st.selectbox(
                "Battery bank voltage", options=[12.0, 24.0, 48.0], index=2,
                format_func=lambda volts: f"{volts:.0f} V", key="pv_bank_v",
            )
            equip_col_a, equip_col_b = st.columns(2)
            panel_wp = equip_col_a.number_input(
                "Panel rating (Wp)", min_value=100.0, max_value=800.0, value=550.0,
                step=50.0, format="%.0f", key="pv_panel_wp",
            )
            module_ah = equip_col_b.number_input(
                "Battery module (Ah)", min_value=50.0, max_value=1000.0, value=200.0,
                step=50.0, format="%.0f", key="pv_module_ah",
            )
            module_v = st.number_input(
                "Battery module voltage (V)", min_value=2.0, max_value=48.0, value=12.0,
                step=2.0, format="%.0f", key="pv_module_v",
            )
        st.markdown(
            '<p class="assumption">Losses cover inverter, wiring, temperature and soiling in one '
            "figure. Autonomy is the number of no-sun days the bank must carry the load. "
            "Confirm module series limits against the charge controller.</p>",
            unsafe_allow_html=True,
        )

    with result_col:
        section_label("02", "Readout")
        try:
            solar_result = solar_pv_battery_sizing(
                daily_energy_kwh=daily_energy,
                peak_sun_hours=sun_hours,
                system_loss_pct=float(losses),
                depth_of_discharge_pct=float(dod_pct),
                battery_voltage_v=battery_voltage,
                autonomy_days=autonomy,
                panel_wp=panel_wp,
                battery_module_ah=module_ah,
                battery_module_voltage_v=module_v,
            )
        except InputError as exc:
            render_solar_error(str(exc))
        else:
            render_solar(solar_result)

st.markdown(
    """
<div class="footer">
  <span>First-pass sizing tool. Verify against local code requirements, utility limits,
    conductor derating and equipment datasheets before installation.</span>
  <span>Formulas: IEEE 141 / IEC 60364 practice</span>
</div>
""",
    unsafe_allow_html=True,
)
