"""Sensor platform for Viomi Vacuum V8."""
from __future__ import annotations

from datetime import timedelta
from functools import partial
import logging

from miio import DeviceException, ViomiVacuum  # pylint: disable=import-error

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_NAME,
    CONF_TOKEN,
    PERCENTAGE,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import DEFAULT_NAME, DOMAIN
from .consumables import CONSUMABLES, consumable_readings_hours

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Viomi Vacuum V8 sensors from a config entry."""
    host = config_entry.data[CONF_HOST]
    token = config_entry.data[CONF_TOKEN]
    name = config_entry.data.get(CONF_NAME, DEFAULT_NAME)
    vacuum = ViomiVacuum(host, token)
    consumables_vacuum = ViomiVacuum(host, token)

    async def _async_update_consumables() -> dict[str, float]:
        try:
            status = await hass.async_add_executor_job(
                consumables_vacuum.consumable_status
            )
            return consumable_readings_hours(status)
        except (
            DeviceException,
            OSError,
            AttributeError,
            IndexError,
            TypeError,
            ValueError,
        ) as err:
            raise UpdateFailed(f"Could not update consumables: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"{name} consumables",
        update_method=_async_update_consumables,
        update_interval=timedelta(hours=1),
    )
    await coordinator.async_refresh()

    async_add_entities(
        [
            ViomiBatterySensor(
                name=name,
                vacuum=vacuum,
                entry_id=config_entry.entry_id,
            ),
            *(
                ViomiConsumableSensor(
                    coordinator=coordinator,
                    consumable=consumable,
                    consumable_name=consumable_name,
                    remaining=remaining,
                    name=name,
                    entry_id=config_entry.entry_id,
                )
                for consumable, consumable_name in CONSUMABLES.items()
                for remaining in (False, True)
            ),
        ],
        update_before_add=True,
    )


class ViomiBatterySensor(SensorEntity):
    """Battery sensor for a Viomi Vacuum V8."""

    _attr_has_entity_name = True
    _attr_name = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(self, name: str, vacuum: ViomiVacuum, entry_id: str) -> None:
        """Initialize the battery sensor."""
        self._vacuum = vacuum
        self._entry_id = entry_id
        self._attr_unique_id = f"{DOMAIN}_{entry_id}_battery"
        self._attr_native_value = None
        self._attr_available = False
        self._is_charging = False
        self._device_name = name

    @property
    def icon(self) -> str:
        """Return the battery icon based on charging status."""
        if self._is_charging:
            return "mdi:battery-charging"
        return self._battery_icon_for_level(self._attr_native_value)

    @staticmethod
    def _battery_icon_for_level(level: int | None) -> str:
        """Return an icon that matches the current battery level."""
        if level is None:
            return "mdi:battery"
        if level <= 10:
            return "mdi:battery-10"
        if level <= 20:
            return "mdi:battery-20"
        if level <= 30:
            return "mdi:battery-30"
        if level <= 40:
            return "mdi:battery-40"
        if level <= 50:
            return "mdi:battery-50"
        if level <= 60:
            return "mdi:battery-60"
        if level <= 70:
            return "mdi:battery-70"
        if level <= 80:
            return "mdi:battery-80"
        if level <= 90:
            return "mdi:battery-90"
        return "mdi:battery"

    @property
    def available(self) -> bool:
        """Return True if the sensor is available."""
        return self._attr_available

    @property
    def device_info(self) -> DeviceInfo:
        """Return shared device info to link with vacuum entity."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry_id)},
            name=self._device_name,
            manufacturer="Viomi",
            model="Vacuum V8",
        )

    async def async_update(self) -> None:
        """Fetch state from the device."""

        def _get_battery_and_charge() -> tuple[int, bool]:
            values = self._vacuum.raw_command(
                "get_prop", ["battary_life", "err_state"]
            )
            battery = int(values[0])

            # Viomi reports charging with err_state 2103.
            is_charging = False
            if len(values) > 1:
                try:
                    is_charging = int(values[1]) == 2103
                except (ValueError, TypeError):
                    is_charging = False

            return battery, is_charging

        try:
            battery, is_charging = await self.hass.async_add_executor_job(
                partial(_get_battery_and_charge)
            )
            self._attr_native_value = battery
            self._is_charging = is_charging
            self._attr_available = True
        except (DeviceException, OSError) as exc:
            self._attr_available = False
            _LOGGER.warning("Could not update battery sensor: %s", exc)


class ViomiConsumableSensor(CoordinatorEntity, SensorEntity):
    """Elapsed-use sensor for one Viomi vacuum consumable."""

    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        consumable: str,
        consumable_name: str,
        remaining: bool,
        name: str,
        entry_id: str,
    ) -> None:
        """Initialize a consumable usage sensor."""
        super().__init__(coordinator)
        self._device_name = name
        self._entry_id = entry_id
        reading = "remaining" if remaining else "used"
        self._reading_key = f"{consumable}_{reading}"
        self._attr_name = (
            f"{consumable_name} remaining life"
            if remaining
            else f"{consumable_name} used"
        )
        self._attr_unique_id = f"{DOMAIN}_{entry_id}_{self._reading_key}"
        self._attr_state_class = (
            SensorStateClass.MEASUREMENT
            if remaining
            else SensorStateClass.TOTAL_INCREASING
        )

    @property
    def native_value(self) -> float | None:
        """Return usage or estimated remaining life in hours."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self._reading_key)

    @property
    def device_info(self) -> DeviceInfo:
        """Return shared device info to link with the vacuum."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry_id)},
            name=self._device_name,
            manufacturer="Viomi",
            model="Vacuum V8",
        )
