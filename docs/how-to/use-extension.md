<!--
Copyright 2026 Terradue

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-->

# Work with InSAR metadata

These examples continue from the Item created in the [tutorial](../tutorials/first-steps.md) and run in order.

## Update or remove fields

```python
insar = InterferometryExtension.ext(item)
insar.apply(temporal_baseline=24)
assert insar.processing_dem == "COP-DEM GLO-30"
insar.processing_dem = None
assert "insar:processing_dem" not in item.properties
insar.clear("geocoding_dem")
assert "insar:geocoding_dem" not in item.properties
```

`ext(item)` requires the current extension schema to be declared already. Use `add_if_missing=True` when first attaching it. `apply()` updates only supplied fields and preserves omitted fields. It accepts Python attribute names, without the `insar:` prefix, and rejects unknown names before changing any fields.

Assigning `None` or calling `clear("field_name")` removes a local field. To write an explicit JSON null instead, use `set_null("field_name")`. Whether null is permitted is checked by schema validation, not by this method.

## Attach asset fields

```python
asset = pystac.Asset(href="https://example.org/interferogram.tif", media_type="image/tiff")
item.add_asset("interferogram", asset)
asset_insar = InterferometryExtension.ext(asset, add_if_missing=True)
assert asset_insar.temporal_baseline == 24
asset_insar.temporal_baseline = 12
assert asset.extra_fields["insar:temporal_baseline"] == 12
assert insar.temporal_baseline == 24

asset_insar.set_null("temporal_baseline")
assert asset_insar.temporal_baseline is None
asset_insar.clear("temporal_baseline")
assert asset_insar.temporal_baseline == 24
```

Attach an asset to its owner before wrapping it so extension membership can be checked or added on the owner. Asset writes affect `asset.extra_fields`. Missing asset fields fall back to the owning Item's properties; an explicit local null masks that fallback. Removing the local field restores inheritance. Collection assets use the same wrapper but have no Item-property fallback.

## Manage Collection summaries

Use `InterferometryExtension.summaries()` for Collections. Passing a Collection to `InterferometryExtension.ext()` raises `pystac.ExtensionTypeError`.

```python
collection = pystac.Collection(
    id="example-insar-collection",
    description="Synthetic InSAR products",
    extent=pystac.Extent(
        pystac.SpatialExtent([[-180.0, -90.0, 180.0, 90.0]]),
        pystac.TemporalExtent([[reference_datetime, secondary_datetime]]),
    ),
    license="proprietary",
)
summaries = InterferometryExtension.summaries(collection, add_if_missing=True)
summaries.reference_datetime = ["2023-02-01T00:00:00Z"]
summaries.super_reference_datetime = ["2023-02-01T00:00:00Z"]
summaries.processing_dem = ["COP-DEM GLO-30", "SRTM"]
summaries.geocoding_dem = ["COP-DEM GLO-30"]
assert summaries.processing_dem == ["COP-DEM GLO-30", "SRTM"]
assert summaries.reference_datetime == ["2023-02-01T00:00:00Z"]

summaries.processing_dem = None
assert "insar:processing_dem" not in collection.summaries.to_dict()
```

Summary setters replace the entire summary, preserving lists, `pystac.RangeSummary` values, or JSON Schema dictionaries. Getters return the complete value; a dictionary with both `minimum` and `maximum` is returned as a `RangeSummary`. Assigning `None` removes the summary. The summary wrapper has no `apply()`, `clear()`, or `set_null()` methods. See the [field reference](../reference/fields.md#collection-summaries) for supported fields and validation boundaries.

## Use Collection item asset definitions

```python
collection.item_assets = {
    "interferogram": pystac.ItemAssetDefinition(
        {"type": "image/tiff", "roles": ["data"]}
    ),
}
definition = collection.item_assets["interferogram"]
definition_insar = InterferometryExtension.ext(definition, add_if_missing=True)
definition_insar.processing_dem = "COP-DEM GLO-30"
assert definition.properties["insar:processing_dem"] == "COP-DEM GLO-30"
```

Retrieve definitions through `collection.item_assets` so they have an owner. Fields are written to the definition's `properties` dictionary, and the extension is declared on its Collection. Definitions do not inherit Item properties.
