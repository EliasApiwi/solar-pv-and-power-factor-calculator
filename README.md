# Solar PV & power factor calculator

Two field calculators for electrical power engineers, on one page:

1. **Three-phase power factor correction** — required capacitor bank in kVAR, before/after line current, and the bank capacitance per phase.
2. **Off-grid solar PV and battery sizing** — array watt-peak, panel count, battery bank Ah and the series/parallel module layout from daily load and peak sun hours.

Every result prints its formula and the substituted numbers, so a design can be reviewed and signed off without opening a spreadsheet.

Built with Python and Streamlit. No database, no accounts: the app is stateless and recalculates on every input change.

## What you get

| Screen | Inputs | Outputs |
| --- | --- | --- |
| Power factor correction | kW, line voltage, existing PF, target PF, 50/60 Hz | Capacitor kVAR, current before/after, current reduction, apparent power, capacitor current, star and delta capacitance |
| Off-grid PV & battery | Daily kWh, peak sun hours, autonomy days, system losses, depth of discharge, bank voltage, panel Wp, battery module Ah and V | Array Wp, panel count and installed kWp, daily yield, usable and required bank kWh, bank Ah, series × parallel battery count |

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/iliasskjaja/solar-pv-and-power-factor-calculator.git
cd solar-pv-and-power-factor-calculator

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens `http://localhost:8501`. To expose it on a network:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

## Tool 1 — Three-phase power factor correction

### Formulas

Symbols: `P` real power in kW, `V` line-to-line voltage in V, `pf₁` existing power factor, `pf₂` target power factor, `f` frequency in Hz, `ω = 2πf`.

```
φ₁ = arccos(pf₁)                      φ₂ = arccos(pf₂)

Reactive power removed:
Qc = P × (tan φ₁ − tan φ₂)            [kVAR]
```

This is the capacitor bank rating. Line current for a balanced three-phase load:

```
I  = P × 1000 / (√3 × V × pf)         [A]
```

Before/after current and the reduction:

```
I₁ = P × 1000 / (√3 × V × pf₁)
I₂ = P × 1000 / (√3 × V × pf₂)
ΔI = I₁ − I₂
ΔI% = ΔI / I₁ × 100
```

Apparent power and capacitor current:

```
S = P / pf                            [kVA]
Ic = Qc × 1000 / (√3 × V)             [A]
```

Capacitance per phase for a balanced bank at a stiff supply (capacitors rated for the full line voltage):

```
C_star  = Qc × 1000 / (ω × V²)        [F] → shown in µF
C_delta = Qc × 1000 / (3 × ω × V²)    [F] → shown in µF
```

### Worked example

500 kW at 400 V, 50 Hz, pf 0.75 raised to 0.95:

| Quantity | Working | Result |
| --- | --- | --- |
| φ₁, φ₂ | arccos(0.75), arccos(0.95) | 41.41°, 18.19° |
| tan φ₁, tan φ₂ | — | 0.8819, 0.3287 |
| Capacitor bank | 500 × (0.8819 − 0.3287) | **276.6 kVAR** |
| Current before | 500 000 / (1.7321 × 400 × 0.75) | **962.3 A** |
| Current after | 500 000 / (1.7321 × 400 × 0.95) | **759.7 A** |
| Current reduction | 962.3 − 759.7 | **202.6 A (21.1%)** |
| Apparent power | 500 / 0.75 → 500 / 0.95 | 666.7 → 526.3 kVA |
| Capacitor current | 276.6 × 1000 / (1.7321 × 400) | 399.2 A |
| Star capacitance | 276 620 / (314.16 × 400²) | **5 503 µF/phase** |
| Delta capacitance | star / 3 | **1 834 µF/phase** |

A 300 kVAR bank (next standard step above 276.6) is the usual procurement choice; the app reports the calculated minimum.

## Tool 2 — Off-grid solar PV and battery sizing

### Formulas

Symbols: `E` daily energy in kWh/day, `PSH` peak sun hours per day, `η` system efficiency (1 − losses), `DoD` depth of discharge as a fraction, `A` autonomy in days, `V_bank` DC bank voltage.

```
η = 1 − system_losses / 100

PV array:
P_array = E × 1000 / (PSH × η)        [Wp]
panels  = ⌈P_array / P_panel⌉
installed Wp = panels × P_panel
daily yield  = installed Wp × PSH × η / 1000   [kWh/day]

Battery bank:
usable kWh  = E × A / η
required kWh = usable kWh / DoD
required Ah  = required kWh × 1000 / V_bank

Module layout:
series   = ⌈V_bank / V_module⌉
parallel = ⌈required Ah / Ah_module⌉
installed Ah = parallel × Ah_module
installed kWh = series × parallel × Ah_module × V_module / 1000
```

Panel and battery counts round up to whole modules, so the installed figures are never below the calculated minimum; the readout shows the oversize percentage for the array.

### Worked example

12 kWh/day, 4.5 peak sun hours, 25% losses, 80% DoD, 48 V bank, 2 days autonomy, 550 Wp panels, 200 Ah / 12 V batteries:

| Quantity | Working | Result |
| --- | --- | --- |
| System efficiency | 1 − 0.25 | 0.75 |
| PV array | 12 000 / (4.5 × 0.75) | **3 555.6 Wp** |
| Panels | ⌈3 555.6 / 550⌉ | **7 panels (3 850 Wp installed)** |
| Daily yield | 3 850 × 4.5 × 0.75 / 1000 | 12.99 kWh/day |
| Usable storage | 12 × 2 / 0.75 | 32.0 kWh |
| Required bank | 32.0 / 0.80 | 40.0 kWh |
| Required capacity | 40 000 / 48 | **833 Ah at 48 V** |
| Series batteries | ⌈48 / 12⌉ | 4 in series |
| Parallel strings | ⌈833.3 / 200⌉ | 5 strings |
| Installed bank | 4 × 5 × 200 Ah × 12 V / 1000 | 48.0 kWh, 1 000 Ah, 20 batteries |

## Assumptions and limits

- Balanced three-phase load at constant kW, sinusoidal voltage, no harmonics. Where VFDs or rectifiers dominate, add detuning reactors and check resonance before specifying capacitors.
- Capacitance values are theoretical bank ratings. Specify capacitors for at least 1.1 × line voltage, with discharge resistors and appropriate switching/contactors.
- Solar losses are entered as one combined figure covering inverter, wiring, temperature and soiling. Peak sun hours come from local irradiation data, not panel nameplate output.
- Battery sizing uses the entered DoD and autonomy; it does not model temperature derating, ageing or charge/discharge efficiency separately. Confirm module series limits against the selected charge controller.
- First-pass sizing for design checks and quotations. Verify against local code requirements, utility limits, conductor derating and equipment datasheets before installation.

## Tests

The calculation core is covered by unit tests, including both worked examples and invalid-input cases:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Project layout

```
app.py                    Streamlit interface and design system (CSS tokens, readout components)
calculations.py           Power factor and solar sizing calculations, input validation
tests/test_calculations.py  Pytest suite for formulas and edge cases
requirements.txt          Runtime dependencies (Streamlit)
requirements-dev.txt      Runtime plus pytest
.streamlit/config.toml    Theme: Instrument Panel palette, monospace type
```
