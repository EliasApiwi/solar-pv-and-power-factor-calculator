import pytest

from calculations import (
    InputError,
    power_factor_correction,
    solar_pv_battery_sizing,
)


def test_power_factor_worked_example():
    result = power_factor_correction(
        real_power_kw=500,
        voltage_v=400,
        pf_initial=0.75,
        pf_target=0.95,
        frequency_hz=50,
    )

    assert result.capacitor_kvar == pytest.approx(276.62, abs=0.02)
    assert result.current_before_a == pytest.approx(962.25, abs=0.02)
    assert result.current_after_a == pytest.approx(759.67, abs=0.02)
    assert result.current_reduction_a == pytest.approx(202.58, abs=0.02)
    assert result.current_reduction_pct == pytest.approx(21.05, abs=0.02)
    assert result.apparent_before_kva == pytest.approx(666.67, abs=0.01)
    assert result.apparent_after_kva == pytest.approx(526.32, abs=0.01)
    assert result.capacitance_star_uf == pytest.approx(5503.11, abs=1.0)
    assert result.capacitance_delta_uf == pytest.approx(1834.37, abs=0.5)


def test_power_factor_higher_target_never_increases_current():
    low = power_factor_correction(
        real_power_kw=250, voltage_v=415, pf_initial=0.8, pf_target=0.85
    )
    high = power_factor_correction(
        real_power_kw=250, voltage_v=415, pf_initial=0.8, pf_target=0.98
    )

    assert high.current_after_a < low.current_after_a
    assert high.capacitor_kvar > low.capacitor_kvar
    assert high.current_before_a == pytest.approx(low.current_before_a)


def test_power_factor_unity_target_is_allowed():
    result = power_factor_correction(
        real_power_kw=100, voltage_v=400, pf_initial=0.7, pf_target=1.0
    )

    assert result.current_after_a == pytest.approx(100000 / (3**0.5 * 400))
    assert result.reactive_after_kvar == pytest.approx(0, abs=1e-9)


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(real_power_kw=0, voltage_v=400, pf_initial=0.7, pf_target=0.9),
        dict(real_power_kw=100, voltage_v=0, pf_initial=0.7, pf_target=0.9),
        dict(real_power_kw=100, voltage_v=400, pf_initial=0.7, pf_target=0.7),
        dict(real_power_kw=100, voltage_v=400, pf_initial=0.7, pf_target=0.5),
        dict(real_power_kw=100, voltage_v=400, pf_initial=1.0, pf_target=0.9),
        dict(real_power_kw=100, voltage_v=400, pf_initial=0.7, pf_target=1.2),
        dict(
            real_power_kw=100,
            voltage_v=400,
            pf_initial=0.7,
            pf_target=0.9,
            frequency_hz=0,
        ),
    ],
)
def test_power_factor_rejects_invalid_inputs(kwargs):
    with pytest.raises(InputError):
        power_factor_correction(**kwargs)


def test_solar_worked_example():
    result = solar_pv_battery_sizing(
        daily_energy_kwh=12,
        peak_sun_hours=4.5,
        system_loss_pct=25,
        depth_of_discharge_pct=80,
        battery_voltage_v=48,
        autonomy_days=2,
        panel_wp=550,
        battery_module_ah=200,
        battery_module_voltage_v=12,
    )

    assert result.system_efficiency == pytest.approx(0.75)
    assert result.array_wp == pytest.approx(3555.56, abs=0.01)
    assert result.panel_count == 7
    assert result.installed_array_wp == 3850
    assert result.daily_yield_kwh == pytest.approx(12.99, abs=0.01)
    assert result.battery_usable_kwh == pytest.approx(32.0, abs=0.01)
    assert result.battery_required_kwh == pytest.approx(40.0, abs=0.01)
    assert result.battery_installed_kwh == pytest.approx(48.0, abs=0.01)
    assert result.battery_ah_required == pytest.approx(833.33, abs=0.01)
    assert result.battery_series_count == 4
    assert result.battery_parallel_count == 5
    assert result.battery_ah_installed == 1000
    assert result.battery_total_count == 20


def test_solar_autonomy_scales_battery_only():
    one_day = solar_pv_battery_sizing(
        daily_energy_kwh=10,
        peak_sun_hours=5,
        system_loss_pct=20,
        depth_of_discharge_pct=80,
        battery_voltage_v=24,
        autonomy_days=1,
        panel_wp=500,
        battery_module_ah=100,
    )
    three_days = solar_pv_battery_sizing(
        daily_energy_kwh=10,
        peak_sun_hours=5,
        system_loss_pct=20,
        depth_of_discharge_pct=80,
        battery_voltage_v=24,
        autonomy_days=3,
        panel_wp=500,
        battery_module_ah=100,
    )

    assert three_days.array_wp == pytest.approx(one_day.array_wp)
    assert three_days.battery_ah_required == pytest.approx(
        one_day.battery_ah_required * 3
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(
            daily_energy_kwh=0,
            peak_sun_hours=4.5,
            system_loss_pct=20,
            depth_of_discharge_pct=80,
            battery_voltage_v=48,
            autonomy_days=2,
            panel_wp=550,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=0,
            system_loss_pct=20,
            depth_of_discharge_pct=80,
            battery_voltage_v=48,
            autonomy_days=2,
            panel_wp=550,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=4.5,
            system_loss_pct=100,
            depth_of_discharge_pct=80,
            battery_voltage_v=48,
            autonomy_days=2,
            panel_wp=550,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=4.5,
            system_loss_pct=20,
            depth_of_discharge_pct=0,
            battery_voltage_v=48,
            autonomy_days=2,
            panel_wp=550,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=4.5,
            system_loss_pct=20,
            depth_of_discharge_pct=80,
            battery_voltage_v=0,
            autonomy_days=2,
            panel_wp=550,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=4.5,
            system_loss_pct=20,
            depth_of_discharge_pct=80,
            battery_voltage_v=48,
            autonomy_days=0,
            panel_wp=550,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=4.5,
            system_loss_pct=20,
            depth_of_discharge_pct=80,
            battery_voltage_v=48,
            autonomy_days=2,
            panel_wp=0,
            battery_module_ah=200,
        ),
        dict(
            daily_energy_kwh=12,
            peak_sun_hours=4.5,
            system_loss_pct=20,
            depth_of_discharge_pct=80,
            battery_voltage_v=48,
            autonomy_days=2,
            panel_wp=550,
            battery_module_ah=0,
        ),
    ],
)
def test_solar_rejects_invalid_inputs(kwargs):
    with pytest.raises(InputError):
        solar_pv_battery_sizing(**kwargs)
