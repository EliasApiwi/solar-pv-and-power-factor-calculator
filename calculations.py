"""Electrical sizing calculations for the power systems toolkit.

All inputs are validated up front: an impossible operating point raises
``InputError`` with a message the interface can show directly, so the UI
never renders a result built from bad data.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import acos, ceil, pi, sqrt, tan


class InputError(ValueError):
    """Raised when the inputs describe a physically impossible case."""


@dataclass(frozen=True)
class PowerFactorResult:
    """Result of a three-phase capacitor bank sizing calculation."""

    real_power_kw: float
    voltage_v: float
    frequency_hz: float
    pf_initial: float
    pf_target: float
    apparent_before_kva: float
    apparent_after_kva: float
    reactive_before_kvar: float
    reactive_after_kvar: float
    capacitor_kvar: float
    capacitor_current_a: float
    current_before_a: float
    current_after_a: float
    current_reduction_a: float
    current_reduction_pct: float
    capacitance_star_uf: float
    capacitance_delta_uf: float


@dataclass(frozen=True)
class SolarResult:
    """Result of an off-grid PV array and battery bank sizing calculation."""

    daily_energy_kwh: float
    peak_sun_hours: float
    system_efficiency: float
    depth_of_discharge: float
    autonomy_days: float
    battery_voltage_v: float
    panel_wp: float
    battery_module_ah: float
    battery_module_voltage_v: float
    array_wp: float
    panel_count: int
    installed_array_wp: float
    daily_yield_kwh: float
    array_oversize_pct: float
    battery_usable_kwh: float
    battery_required_kwh: float
    battery_installed_kwh: float
    battery_ah_required: float
    battery_ah_installed: float
    battery_series_count: int
    battery_parallel_count: int
    battery_total_count: int


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise InputError(message)


def power_factor_correction(
    *,
    real_power_kw: float,
    voltage_v: float,
    pf_initial: float,
    pf_target: float,
    frequency_hz: float = 50.0,
) -> PowerFactorResult:
    """Size a three-phase capacitor bank to lift the power factor.

    Qc = P * (tan(acos(pf1)) - tan(acos(pf2)))   [kVAR]
    I  = P * 1000 / (sqrt(3) * V * pf)           [A, line current]

    The capacitance figures assume a balanced bank and a stiff supply:
    star C = Qc / (omega * V^2), delta C = Qc / (3 * omega * V^2).
    """
    _require(real_power_kw > 0, "Real power must be greater than 0 kW.")
    _require(voltage_v > 0, "Line voltage must be greater than 0 V.")
    _require(0 < pf_initial < 1, "Existing power factor must be between 0 and 1.")
    _require(0 < pf_target <= 1, "Target power factor must be between 0 and 1.")
    _require(
        pf_target > pf_initial,
        "Target power factor must be higher than the existing power factor.",
    )
    _require(frequency_hz > 0, "Frequency must be greater than 0 Hz.")

    phi_initial = acos(pf_initial)
    phi_target = acos(pf_target)

    reactive_before_kvar = real_power_kw * tan(phi_initial)
    reactive_after_kvar = real_power_kw * tan(phi_target)
    capacitor_kvar = reactive_before_kvar - reactive_after_kvar

    apparent_before_kva = real_power_kw / pf_initial
    apparent_after_kva = real_power_kw / pf_target

    current_before_a = real_power_kw * 1000 / (sqrt(3) * voltage_v * pf_initial)
    current_after_a = real_power_kw * 1000 / (sqrt(3) * voltage_v * pf_target)
    current_reduction_a = current_before_a - current_after_a
    current_reduction_pct = current_reduction_a / current_before_a * 100

    capacitor_current_a = capacitor_kvar * 1000 / (sqrt(3) * voltage_v)

    omega = 2 * pi * frequency_hz
    capacitance_star_uf = capacitor_kvar * 1000 / (omega * voltage_v**2) * 1e6
    capacitance_delta_uf = capacitance_star_uf / 3

    return PowerFactorResult(
        real_power_kw=real_power_kw,
        voltage_v=voltage_v,
        frequency_hz=frequency_hz,
        pf_initial=pf_initial,
        pf_target=pf_target,
        apparent_before_kva=apparent_before_kva,
        apparent_after_kva=apparent_after_kva,
        reactive_before_kvar=reactive_before_kvar,
        reactive_after_kvar=reactive_after_kvar,
        capacitor_kvar=capacitor_kvar,
        capacitor_current_a=capacitor_current_a,
        current_before_a=current_before_a,
        current_after_a=current_after_a,
        current_reduction_a=current_reduction_a,
        current_reduction_pct=current_reduction_pct,
        capacitance_star_uf=capacitance_star_uf,
        capacitance_delta_uf=capacitance_delta_uf,
    )


def solar_pv_battery_sizing(
    *,
    daily_energy_kwh: float,
    peak_sun_hours: float,
    system_loss_pct: float,
    depth_of_discharge_pct: float,
    battery_voltage_v: float,
    autonomy_days: float,
    panel_wp: float,
    battery_module_ah: float,
    battery_module_voltage_v: float = 12.0,
) -> SolarResult:
    """Size an off-grid PV array and battery bank.

    eta = 1 - losses/100
    array Wp   = E_daily * 1000 / (PSH * eta)
    usable kWh = E_daily * autonomy / eta
    bank kWh   = usable / (DoD/100),  bank Ah = bank kWh * 1000 / V_bank
    """
    _require(daily_energy_kwh > 0, "Daily energy use must be greater than 0 kWh.")
    _require(0 < peak_sun_hours <= 24, "Peak sun hours must be between 0 and 24.")
    _require(0 <= system_loss_pct < 100, "System losses must be below 100%.")
    _require(
        0 < depth_of_discharge_pct <= 100,
        "Depth of discharge must be between 0 and 100%.",
    )
    _require(battery_voltage_v > 0, "Battery bank voltage must be greater than 0 V.")
    _require(autonomy_days > 0, "Autonomy must be greater than 0 days.")
    _require(panel_wp > 0, "Panel rating must be greater than 0 Wp.")
    _require(battery_module_ah > 0, "Battery module capacity must be greater than 0 Ah.")
    _require(
        battery_module_voltage_v > 0,
        "Battery module voltage must be greater than 0 V.",
    )

    efficiency = 1 - system_loss_pct / 100
    dod = depth_of_discharge_pct / 100

    array_wp = daily_energy_kwh * 1000 / (peak_sun_hours * efficiency)
    panel_count = max(1, ceil(array_wp / panel_wp))
    installed_array_wp = panel_count * panel_wp
    daily_yield_kwh = installed_array_wp * peak_sun_hours * efficiency / 1000

    battery_usable_kwh = daily_energy_kwh * autonomy_days / efficiency
    battery_required_kwh = battery_usable_kwh / dod
    battery_ah_required = battery_required_kwh * 1000 / battery_voltage_v

    battery_series_count = max(
        1, ceil(battery_voltage_v / battery_module_voltage_v)
    )
    battery_parallel_count = max(1, ceil(battery_ah_required / battery_module_ah))
    battery_ah_installed = battery_parallel_count * battery_module_ah
    battery_installed_kwh = (
        battery_series_count
        * battery_parallel_count
        * battery_module_ah
        * battery_module_voltage_v
        / 1000
    )
    battery_total_count = battery_series_count * battery_parallel_count
    array_oversize_pct = (installed_array_wp / array_wp - 1) * 100

    return SolarResult(
        daily_energy_kwh=daily_energy_kwh,
        peak_sun_hours=peak_sun_hours,
        system_efficiency=efficiency,
        depth_of_discharge=dod,
        autonomy_days=autonomy_days,
        battery_voltage_v=battery_voltage_v,
        panel_wp=panel_wp,
        battery_module_ah=battery_module_ah,
        battery_module_voltage_v=battery_module_voltage_v,
        array_wp=array_wp,
        panel_count=panel_count,
        installed_array_wp=installed_array_wp,
        daily_yield_kwh=daily_yield_kwh,
        array_oversize_pct=array_oversize_pct,
        battery_usable_kwh=battery_usable_kwh,
        battery_required_kwh=battery_required_kwh,
        battery_installed_kwh=battery_installed_kwh,
        battery_ah_required=battery_ah_required,
        battery_ah_installed=battery_ah_installed,
        battery_series_count=battery_series_count,
        battery_parallel_count=battery_parallel_count,
        battery_total_count=battery_total_count,
    )
