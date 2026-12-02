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

# InSAR fields

`InterferometryExtension` exposes all nine fields below for Items, Assets, and item asset definitions. Values are stored in Item `properties`, Asset `extra_fields`, or the item asset definition's `properties` dictionary.

| STAC field | Python property | Value and meaning |
| --- | --- | --- |
| `insar:perpendicular_baseline` | `perpendicular_baseline` | Number: perpendicular baseline in meters. |
| `insar:temporal_baseline` | `temporal_baseline` | Number: temporal baseline in days. |
| `insar:height_of_ambiguity` | `height_of_ambiguity` | Number: height of ambiguity in meters. |
| `insar:reference_datetime` | `reference_datetime` | String: reference acquisition datetime. |
| `insar:secondary_datetime` | `secondary_datetime` | String: secondary acquisition datetime. |
| `insar:super_reference_datetime` | `super_reference_datetime` | String: super-reference acquisition datetime. |
| `insar:atmospheric_correction` | `atmospheric_correction` | String describing the atmospheric correction. |
| `insar:processing_dem` | `processing_dem` | String identifying the DEM used during interferogram processing. |
| `insar:geocoding_dem` | `geocoding_dem` | String identifying the DEM used during geocoding. |

Numeric properties are annotated as `float | None`; string properties as `str | None`. Setters preserve values without numeric coercion or datetime conversion. Supply extension datetimes as RFC 3339 strings, not Python `datetime` objects.

## Updates, removal, and nulls

Every getter can return `None` for an absent field or explicit null. Asset getters fall back to owning Item properties when a local field is absent. A local null prevents that fallback.

Every setter accepts `None` to remove its local field. `clear("processing_dem")` also removes the local field; `set_null("processing_dem")` writes JSON null. These methods take Python property names and raise `KeyError` for unknown names.

`apply(**values)` updates only supplied properties. Unknown names raise `TypeError` and unsupported field targets raise `pystac.ExtensionTypeError`, both before any supplied field is changed. Omitted values remain untouched; explicitly supplied `None` removes a field.

## Runtime checks

The wrapper checks extension membership, supported object types, and field applicability. Setters do not enforce value types, numeric ranges, datetime formats, or relationships among acquisitions. Type annotations describe the intended interface but are not runtime validators. Reading existing metadata does not validate it either.

Use validation on the owning STAC object to enforce schema constraints, including whether a field permits null. Neither `apply()` nor serialization validates the schema. See [validation boundaries](../explanation/architecture.md#validation-boundaries).

## Collection summaries

`InterferometryExtension.summaries(collection)` exposes four properties:

| Python property | Summarized values |
| --- | --- |
| `reference_datetime` | Reference acquisition datetime strings. |
| `super_reference_datetime` | Super-reference acquisition datetime strings. |
| `processing_dem` | Processing DEM identifiers. |
| `geocoding_dem` | Geocoding DEM identifiers. |

The wrapper accepts and preserves lists, `pystac.RangeSummary` values, and JSON Schema dictionaries. Getters return the whole summary, or `None` when absent; dictionaries containing both `minimum` and `maximum` are returned as `RangeSummary` objects. Datetime strings are not parsed. An empty list remains an empty list.

Setters replace the entire previous summary; assigning `None` removes it. These storage types do not guarantee schema validity for every field: validate the Collection to check the chosen representation. The helper does not aggregate Items automatically or expose summaries for the other five InSAR fields. It has no bulk `apply()` method.
