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

"""Exercise the generated extension against its supported STAC objects.

Run with pytest from the project root. The local source is loaded explicitly
so an extension bundled with PySTAC cannot mask the generated implementation.
These tests exercise accessor semantics, not full schema conformance.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

import pystac

if TYPE_CHECKING:
    from types import ModuleType


@pytest.fixture(scope="module")
def generated() -> ModuleType:
    """Load this project's extension without requiring package installation."""
    path = Path(__file__).resolve().parents[1] / "src/pystac/extensions/insar.py"
    spec = importlib.util.spec_from_file_location("_generated_insar", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load generated extension: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "name,key",
    [
        ("atmospheric_correction", "insar:atmospheric_correction"),
        ("geocoding_dem", "insar:geocoding_dem"),
        ("height_of_ambiguity", "insar:height_of_ambiguity"),
        ("perpendicular_baseline", "insar:perpendicular_baseline"),
        ("processing_dem", "insar:processing_dem"),
        ("reference_datetime", "insar:reference_datetime"),
        ("secondary_datetime", "insar:secondary_datetime"),
        ("super_reference_datetime", "insar:super_reference_datetime"),
        ("temporal_baseline", "insar:temporal_baseline"),
    ],
)
def test_item_field_lifecycle(generated: ModuleType, name: str, key: str) -> None:
    """Check registration, explicit nulls, and removal on a item."""
    owner = pystac.Item("test", None, None, datetime(2026, 1, 1, tzinfo=UTC), {})
    obj = owner
    extension = generated.InterferometryExtension.ext(obj, add_if_missing=True)
    assert "https://stac-extensions.github.io/insar/v1.1.0/schema.json" in owner.stac_extensions
    generated.InterferometryExtension.ext(obj, add_if_missing=True)
    assert (
        owner.stac_extensions.count("https://stac-extensions.github.io/insar/v1.1.0/schema.json")
        == 1
    )
    assert getattr(extension, name) is None
    extension.set_null(name)
    assert key in extension.properties
    assert extension.properties[key] is None
    assert getattr(extension, name) is None
    setattr(extension, name, None)
    assert key not in extension.properties
    extension.set_null(name)
    extension.clear(name)
    assert key not in extension.properties
    with pytest.raises(TypeError):
        extension.apply(**{"not:a:generated:field": "invalid"})


@pytest.mark.parametrize(
    "name,key",
    [
        ("atmospheric_correction", "insar:atmospheric_correction"),
        ("geocoding_dem", "insar:geocoding_dem"),
        ("height_of_ambiguity", "insar:height_of_ambiguity"),
        ("perpendicular_baseline", "insar:perpendicular_baseline"),
        ("processing_dem", "insar:processing_dem"),
        ("reference_datetime", "insar:reference_datetime"),
        ("secondary_datetime", "insar:secondary_datetime"),
        ("super_reference_datetime", "insar:super_reference_datetime"),
        ("temporal_baseline", "insar:temporal_baseline"),
    ],
)
def test_asset_field_lifecycle(generated: ModuleType, name: str, key: str) -> None:
    """Check registration, explicit nulls, and removal on a asset."""
    owner = pystac.Item("test", None, None, datetime(2026, 1, 1, tzinfo=UTC), {})
    obj = pystac.Asset("https://example.org/data.tif")
    owner.add_asset("data", obj)
    extension = generated.InterferometryExtension.ext(obj, add_if_missing=True)
    assert "https://stac-extensions.github.io/insar/v1.1.0/schema.json" in owner.stac_extensions
    generated.InterferometryExtension.ext(obj, add_if_missing=True)
    assert (
        owner.stac_extensions.count("https://stac-extensions.github.io/insar/v1.1.0/schema.json")
        == 1
    )
    assert getattr(extension, name) is None
    extension.set_null(name)
    assert key in extension.properties
    assert extension.properties[key] is None
    assert getattr(extension, name) is None
    setattr(extension, name, None)
    assert key not in extension.properties
    extension.set_null(name)
    extension.clear(name)
    assert key not in extension.properties
    with pytest.raises(TypeError):
        extension.apply(**{"not:a:generated:field": "invalid"})


@pytest.mark.parametrize(
    "name,key",
    [
        ("atmospheric_correction", "insar:atmospheric_correction"),
        ("geocoding_dem", "insar:geocoding_dem"),
        ("height_of_ambiguity", "insar:height_of_ambiguity"),
        ("perpendicular_baseline", "insar:perpendicular_baseline"),
        ("processing_dem", "insar:processing_dem"),
        ("reference_datetime", "insar:reference_datetime"),
        ("secondary_datetime", "insar:secondary_datetime"),
        ("super_reference_datetime", "insar:super_reference_datetime"),
        ("temporal_baseline", "insar:temporal_baseline"),
    ],
)
def test_item_asset_field_lifecycle(generated: ModuleType, name: str, key: str) -> None:
    """Check registration, explicit nulls, and removal on a item_asset."""
    owner = pystac.Collection(
        "test",
        "Generated extension test",
        pystac.Extent(
            pystac.SpatialExtent([-180, -90, 180, 90]),
            pystac.TemporalExtent([[datetime(2026, 1, 1, tzinfo=UTC), None]]),
        ),
    )
    obj = pystac.ItemAssetDefinition({"title": "Data"})
    obj.set_owner(owner)
    extension = generated.InterferometryExtension.ext(obj, add_if_missing=True)
    assert "https://stac-extensions.github.io/insar/v1.1.0/schema.json" in owner.stac_extensions
    generated.InterferometryExtension.ext(obj, add_if_missing=True)
    assert (
        owner.stac_extensions.count("https://stac-extensions.github.io/insar/v1.1.0/schema.json")
        == 1
    )
    assert getattr(extension, name) is None
    extension.set_null(name)
    assert key in extension.properties
    assert extension.properties[key] is None
    assert getattr(extension, name) is None
    setattr(extension, name, None)
    assert key not in extension.properties
    extension.set_null(name)
    extension.clear(name)
    assert key not in extension.properties
    with pytest.raises(TypeError):
        extension.apply(**{"not:a:generated:field": "invalid"})
