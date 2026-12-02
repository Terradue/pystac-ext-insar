# Copyright 2026 Terradue
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Implementation of the STAC :stac-ext:`InSAR Extension <insar>`."""

from __future__ import annotations

from typing import (
    Any,
    Generic,
    TypeVar,
    cast,
)

from pystac.extensions.base import (
    ExtensionManagementMixin,
    PropertiesExtension,
    SummariesExtension,
)

import pystac

SCHEMA_URI = "https://stac-extensions.github.io/insar/v1.1.0/schema.json"
FIELD_TARGETS = {
    "insar:atmospheric_correction": ["asset", "item", "item_asset"],
    "insar:geocoding_dem": ["asset", "item", "item_asset", "summary"],
    "insar:height_of_ambiguity": ["asset", "item", "item_asset"],
    "insar:perpendicular_baseline": ["asset", "item", "item_asset"],
    "insar:processing_dem": ["asset", "item", "item_asset", "summary"],
    "insar:reference_datetime": ["asset", "item", "item_asset", "summary"],
    "insar:secondary_datetime": ["asset", "item", "item_asset"],
    "insar:super_reference_datetime": ["asset", "item", "item_asset", "summary"],
    "insar:temporal_baseline": ["asset", "item", "item_asset"],
}
FIELD_NAMES = {
    "atmospheric_correction": "insar:atmospheric_correction",
    "geocoding_dem": "insar:geocoding_dem",
    "height_of_ambiguity": "insar:height_of_ambiguity",
    "perpendicular_baseline": "insar:perpendicular_baseline",
    "processing_dem": "insar:processing_dem",
    "reference_datetime": "insar:reference_datetime",
    "secondary_datetime": "insar:secondary_datetime",
    "super_reference_datetime": "insar:super_reference_datetime",
    "temporal_baseline": "insar:temporal_baseline",
}
TARGETS = ["asset", "item", "item_asset", "summary"]
T = TypeVar("T", bound="pystac.Item | pystac.Asset | pystac.ItemAssetDefinition")


def _target_for(obj: object) -> str:
    """Identify supported STAC targets, checking Collection before its Catalog base."""
    target_types = (
        (pystac.Collection, "collection"),
        (pystac.Catalog, "catalog"),
        (pystac.Item, "item"),
        (pystac.Asset, "asset"),
        (pystac.ItemAssetDefinition, "item_asset"),
        (pystac.Link, "link"),
    )
    for object_type, target in target_types:
        if isinstance(obj, object_type):
            if target not in TARGETS:
                break
            return target
    raise pystac.ExtensionTypeError(f"Unsupported extension target: {type(obj).__name__}")


def _encode(value: Any) -> Any:
    """Convert generated objects at any depth into plain JSON containers."""
    if isinstance(value, dict):
        return {key: _encode(child) for key, child in value.items()}
    if isinstance(value, (list, tuple)):
        return [_encode(child) for child in value]
    return value


class InterferometryExtension(
    PropertiesExtension,
    ExtensionManagementMixin[pystac.Item | pystac.Collection | pystac.Catalog],
    Generic[T],
):
    """Typed property wrapper; use ext() to check/register the extension.

    Setters preserve JSON representations, including date/time strings and nested
    dictionaries. None removes a property; set_null() explicitly writes JSON null.
    Validate the owning STAC object to enforce full schema constraints.
    """

    def __init__(self, obj: T, target: str) -> None:
        """Bind a schema-supported STAC object's metadata for live updates."""
        self.obj: T = obj
        self._target = target
        self.additional_read_properties: list[dict[str, Any]] | None = None
        if isinstance(obj, (pystac.Item, pystac.ItemAssetDefinition)):
            self.properties = obj.properties
        else:
            self.properties = obj.extra_fields
        if isinstance(obj, pystac.Asset) and isinstance(obj.owner, pystac.Item):
            self.additional_read_properties = [obj.owner.properties]

    @classmethod
    def get_schema_uri(cls) -> str:
        """The canonical schema identifier used for extension registration."""
        return SCHEMA_URI

    @classmethod
    def has_extension(cls, obj: pystac.STACObject) -> bool:
        """Check this exact schema version; migrations are not generated."""
        return SCHEMA_URI in (obj.stac_extensions or [])

    @classmethod
    def ext(cls, obj: T, add_if_missing: bool = False) -> InterferometryExtension[T]:
        """Wrap a schema-supported object and optionally register its extension."""
        target = _target_for(obj)
        if isinstance(obj, (pystac.Asset, pystac.ItemAssetDefinition, pystac.Link)):
            cls.ensure_owner_has_extension(obj, add_if_missing)
        else:
            cls.ensure_has_extension(obj, add_if_missing)
        return cls(obj, target)

    def _check_field(self, key: str) -> None:
        if self._target not in FIELD_TARGETS[key]:
            raise pystac.ExtensionTypeError(f"{key} does not apply to {self._target}")

    def clear(self, name: str) -> None:
        """Remove a field using its generated Python attribute name."""
        key = FIELD_NAMES[name]
        self._check_field(key)
        self.properties.pop(key, None)

    def set_null(self, name: str) -> None:
        """Write explicit JSON null; schema validation checks whether it is permitted."""
        key = FIELD_NAMES[name]
        self._check_field(key)
        self._set_property(key, None, pop_if_none=False)

    def apply(self, **values: Any) -> None:
        """Update only supplied fields; omitted fields are preserved.

        Keys are generated Python attribute names. Unknown or inapplicable fields
        are rejected before mutation. Validate the STAC object to check values afterwards.
        """
        for name in values:
            if name not in FIELD_NAMES:
                raise TypeError(f"Unknown extension field: {name}")
            self._check_field(FIELD_NAMES[name])
        for name, value in values.items():
            setattr(self, name, value)

    @property
    def atmospheric_correction(self) -> str | None:
        "insar:atmospheric_correction"
        self._check_field("insar:atmospheric_correction")
        if "insar:atmospheric_correction" in self.properties:
            return cast("str | None", self.properties["insar:atmospheric_correction"])
        return cast("str | None", self._get_property("insar:atmospheric_correction", object))

    @atmospheric_correction.setter
    def atmospheric_correction(self, value: str | None) -> None:
        self._check_field("insar:atmospheric_correction")
        self._set_property("insar:atmospheric_correction", _encode(value))

    @property
    def geocoding_dem(self) -> str | None:
        "insar:geocoding_dem"
        self._check_field("insar:geocoding_dem")
        if "insar:geocoding_dem" in self.properties:
            return cast("str | None", self.properties["insar:geocoding_dem"])
        return cast("str | None", self._get_property("insar:geocoding_dem", object))

    @geocoding_dem.setter
    def geocoding_dem(self, value: str | None) -> None:
        self._check_field("insar:geocoding_dem")
        self._set_property("insar:geocoding_dem", _encode(value))

    @property
    def height_of_ambiguity(self) -> float | None:
        "insar:height_of_ambiguity"
        self._check_field("insar:height_of_ambiguity")
        if "insar:height_of_ambiguity" in self.properties:
            return cast("float | None", self.properties["insar:height_of_ambiguity"])
        return cast("float | None", self._get_property("insar:height_of_ambiguity", object))

    @height_of_ambiguity.setter
    def height_of_ambiguity(self, value: float | None) -> None:
        self._check_field("insar:height_of_ambiguity")
        self._set_property("insar:height_of_ambiguity", _encode(value))

    @property
    def perpendicular_baseline(self) -> float | None:
        "insar:perpendicular_baseline"
        self._check_field("insar:perpendicular_baseline")
        if "insar:perpendicular_baseline" in self.properties:
            return cast("float | None", self.properties["insar:perpendicular_baseline"])
        return cast("float | None", self._get_property("insar:perpendicular_baseline", object))

    @perpendicular_baseline.setter
    def perpendicular_baseline(self, value: float | None) -> None:
        self._check_field("insar:perpendicular_baseline")
        self._set_property("insar:perpendicular_baseline", _encode(value))

    @property
    def processing_dem(self) -> str | None:
        "insar:processing_dem"
        self._check_field("insar:processing_dem")
        if "insar:processing_dem" in self.properties:
            return cast("str | None", self.properties["insar:processing_dem"])
        return cast("str | None", self._get_property("insar:processing_dem", object))

    @processing_dem.setter
    def processing_dem(self, value: str | None) -> None:
        self._check_field("insar:processing_dem")
        self._set_property("insar:processing_dem", _encode(value))

    @property
    def reference_datetime(self) -> str | None:
        "insar:reference_datetime"
        self._check_field("insar:reference_datetime")
        if "insar:reference_datetime" in self.properties:
            return cast("str | None", self.properties["insar:reference_datetime"])
        return cast("str | None", self._get_property("insar:reference_datetime", object))

    @reference_datetime.setter
    def reference_datetime(self, value: str | None) -> None:
        self._check_field("insar:reference_datetime")
        self._set_property("insar:reference_datetime", _encode(value))

    @property
    def secondary_datetime(self) -> str | None:
        "insar:secondary_datetime"
        self._check_field("insar:secondary_datetime")
        if "insar:secondary_datetime" in self.properties:
            return cast("str | None", self.properties["insar:secondary_datetime"])
        return cast("str | None", self._get_property("insar:secondary_datetime", object))

    @secondary_datetime.setter
    def secondary_datetime(self, value: str | None) -> None:
        self._check_field("insar:secondary_datetime")
        self._set_property("insar:secondary_datetime", _encode(value))

    @property
    def super_reference_datetime(self) -> str | None:
        "insar:super_reference_datetime"
        self._check_field("insar:super_reference_datetime")
        if "insar:super_reference_datetime" in self.properties:
            return cast("str | None", self.properties["insar:super_reference_datetime"])
        return cast("str | None", self._get_property("insar:super_reference_datetime", object))

    @super_reference_datetime.setter
    def super_reference_datetime(self, value: str | None) -> None:
        self._check_field("insar:super_reference_datetime")
        self._set_property("insar:super_reference_datetime", _encode(value))

    @property
    def temporal_baseline(self) -> float | None:
        "insar:temporal_baseline"
        self._check_field("insar:temporal_baseline")
        if "insar:temporal_baseline" in self.properties:
            return cast("float | None", self.properties["insar:temporal_baseline"])
        return cast("float | None", self._get_property("insar:temporal_baseline", object))

    @temporal_baseline.setter
    def temporal_baseline(self, value: float | None) -> None:
        self._check_field("insar:temporal_baseline")
        self._set_property("insar:temporal_baseline", _encode(value))

    @classmethod
    def summaries(
        cls, obj: pystac.Collection, add_if_missing: bool = False
    ) -> SummariesInterferometryExtension:
        """Wrap schema-declared Collection summaries and optionally register the extension."""
        if not isinstance(obj, pystac.Collection):
            raise pystac.ExtensionTypeError("Summaries require a Collection")
        cls.ensure_has_extension(obj, add_if_missing)
        return SummariesInterferometryExtension(obj)


class SummariesInterferometryExtension(SummariesExtension):
    """Collection summaries; ranges, lists and JSON Schema objects are preserved."""

    @property
    def geocoding_dem(self) -> list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None:
        value = self.summaries.to_dict().get("insar:geocoding_dem")
        if isinstance(value, dict) and "minimum" in value and "maximum" in value:
            return self.summaries.get_range("insar:geocoding_dem")
        return value

    @geocoding_dem.setter
    def geocoding_dem(
        self, value: list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None
    ) -> None:
        self.summaries.remove("insar:geocoding_dem")
        self._set_summary("insar:geocoding_dem", value)

    @property
    def processing_dem(self) -> list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None:
        value = self.summaries.to_dict().get("insar:processing_dem")
        if isinstance(value, dict) and "minimum" in value and "maximum" in value:
            return self.summaries.get_range("insar:processing_dem")
        return value

    @processing_dem.setter
    def processing_dem(
        self, value: list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None
    ) -> None:
        self.summaries.remove("insar:processing_dem")
        self._set_summary("insar:processing_dem", value)

    @property
    def reference_datetime(self) -> list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None:
        value = self.summaries.to_dict().get("insar:reference_datetime")
        if isinstance(value, dict) and "minimum" in value and "maximum" in value:
            return self.summaries.get_range("insar:reference_datetime")
        return value

    @reference_datetime.setter
    def reference_datetime(
        self, value: list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None
    ) -> None:
        self.summaries.remove("insar:reference_datetime")
        self._set_summary("insar:reference_datetime", value)

    @property
    def super_reference_datetime(
        self,
    ) -> list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None:
        value = self.summaries.to_dict().get("insar:super_reference_datetime")
        if isinstance(value, dict) and "minimum" in value and "maximum" in value:
            return self.summaries.get_range("insar:super_reference_datetime")
        return value

    @super_reference_datetime.setter
    def super_reference_datetime(
        self, value: list[Any] | pystac.RangeSummary[Any] | dict[str, Any] | None
    ) -> None:
        self.summaries.remove("insar:super_reference_datetime")
        self._set_summary("insar:super_reference_datetime", value)
