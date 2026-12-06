"""Nexia thermostat runtime history."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class RuntimeHistoryReport(Enum):
    """Runtime history report periods, keyed by the thermostat feature action."""

    DAILY = "get_runtime_history"
    MONTHLY = "get_monthly_runtime_history"


@dataclass(frozen=True)
class RuntimeHistorySeries:
    """One series of a runtime history report.

    ``key`` is the API's stable identifier (``cool``, ``cool_stage2``,
    ``heat_aux``, ``outdoor_high_temperature``, ...); ``name`` is its display
    label. Missing values, which the API sends as ``"-"``, are ``None``.
    """

    key: str
    name: str
    values: list[float | None]


@dataclass(frozen=True)
class RuntimeHistory:
    """A runtime history report as returned by the thermostat.

    ``labels`` are the period labels in order, oldest first (``"Sat"`` or
    ``"Nov"``); every series has one value per label. ``runtime`` holds the
    equipment runtime series in hours; ``conditions`` holds the temperature
    and humidity series the report carries alongside.
    """

    labels: list[str]
    runtime: dict[str, RuntimeHistorySeries] = field(default_factory=dict)
    conditions: dict[str, RuntimeHistorySeries] = field(default_factory=dict)

    @classmethod
    def from_json(cls, result: dict[str, Any]) -> RuntimeHistory:
        """Build a report from the ``result`` of a runtime history response."""
        chart = result["chart"]
        table = result.get("table") or {}
        labels = [str(label) for label in chart["xAxis"]["categories"]]
        return cls(
            labels=labels,
            runtime=_parse_series(chart.get("series", [])),
            conditions=_parse_series(table.get("series", [])),
        )


def _parse_series(series: list[dict[str, Any]]) -> dict[str, RuntimeHistorySeries]:
    return {
        item["state"]: RuntimeHistorySeries(
            key=item["state"],
            name=item["name"],
            values=[_to_float(value) for value in item["data"]],
        )
        for item in series
    }


def _to_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
