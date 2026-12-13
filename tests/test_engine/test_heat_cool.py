"""HEAT and COOL are independent: cool the last batch while preheating the next."""

from __future__ import annotations

import unittest.mock as mock

from roastmaster.app import RoastSession, _handle_input
from roastmaster.hal.base import InputEvent


def _env():
    session = RoastSession()
    device = mock.MagicMock()
    device.get_state.return_value = None
    return session, device, mock.MagicMock()


def test_heat_on_leaves_cooling_running():
    session, device, hal = _env()
    assert _handle_input(InputEvent.COOL_TOGGLE, session, device, hal) == "COOL ON"
    device.reset_mock()

    assert _handle_input(InputEvent.HEAT_TOGGLE, session, device, hal) == "HEAT ON"
    assert session.heat_enabled and session.cooling_enabled
    device.set_cooling_switch.assert_not_called()
    device.set_heating_switch.assert_called_once_with(True)


def test_cool_on_leaves_heat_running():
    session, device, hal = _env()
    _handle_input(InputEvent.HEAT_TOGGLE, session, device, hal)
    device.reset_mock()

    assert _handle_input(InputEvent.COOL_TOGGLE, session, device, hal) == "COOL ON"
    assert session.heat_enabled and session.cooling_enabled
    device.set_heating_switch.assert_not_called()
    device.set_heater.assert_not_called()
    device.set_cooling_switch.assert_called_once_with(True)


def test_each_toggle_turns_off_only_itself():
    session, device, hal = _env()
    _handle_input(InputEvent.HEAT_TOGGLE, session, device, hal)
    _handle_input(InputEvent.COOL_TOGGLE, session, device, hal)

    assert _handle_input(InputEvent.COOL_TOGGLE, session, device, hal) == "COOL OFF"
    assert session.heat_enabled and not session.cooling_enabled

    _handle_input(InputEvent.COOL_TOGGLE, session, device, hal)
    assert _handle_input(InputEvent.HEAT_TOGGLE, session, device, hal) == "HEAT OFF"
    assert session.cooling_enabled and not session.heat_enabled
