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

# Scope, architecture, and validation

## Package structure

The distribution is named `pystac-ext-insar`, while the import path is `pystac.extensions.insar`. The wheel excludes the shared `pystac.extensions` initializer owned by PySTAC.

`InterferometryExtension.ext()` returns one generic wrapper for an Item, Asset, or ItemAssetDefinition. It writes directly into the wrapped object's dictionaries, so serialization uses PySTAC's normal `to_dict()` method. The package stores metadata; it does not generate interferograms, calculate baselines, or retrieve DEMs. Collections, Catalogs, and Links are not accepted by `ext()`.

Asset wrappers write local extra fields and fall back to owning Item properties on reads when a local field is absent. An explicit local null masks the Item value. Extension membership for assets and item asset definitions is managed through their owner. Collection assets and item asset definitions do not have the Item-property fallback.

## Collection summaries

Collections use `InterferometryExtension.summaries()`, which returns `SummariesInterferometryExtension`. It supports reference datetime, super-reference datetime, and the two DEM properties. It preserves complete lists, ranges, and JSON Schema dictionaries instead of reducing summaries to a single value. Setters replace a summary and `None` removes it. The helper does not compute summaries from Items.

## Validation boundaries

The wrapper checks extension registration and supported targets. Setters preserve supplied values without validating their types, formats, ranges, or relationships. Extension datetime values remain strings; numeric values are not coerced. Type annotations guide callers but do not enforce constraints at runtime.

`apply()` checks all supplied field names and target applicability before mutation, then updates only those fields. Unknown names are rejected without changing existing fields. This is not value validation or a general transaction mechanism. `clear()` removes a field, while `set_null()` writes explicit JSON null regardless of whether the schema permits it.

For full STAC and extension validation, install PySTAC's validation extra with `python -m pip install "pystac[validation]"` and call `item.validate()` or `collection.validate()` on the owning object. Validation may retrieve remote schemas, so the referenced schema URLs must be accessible or supplied through an application-configured validator. Neither `apply()` nor `to_dict()` performs JSON Schema validation.

The [field reference](../reference/fields.md) describes the supported fields and summaries.

## Schema version and migration

The implementation declares `https://stac-extensions.github.io/insar/v1.1.0/schema.json`. `has_extension()` checks this exact URI. A legacy `insar` identifier or a v1.0.0 URI does not satisfy that check. `add_if_missing=True` registers the current URI but does not migrate existing metadata or remove older URIs.

The current module exposes `InterferometryExtension` and `SummariesInterferometryExtension`. The earlier `InsarExtension`, target-specific wrapper classes, and migration hook objects are no longer exported. When updating callers, use the new class names, pass datetime strings, rely on partial `apply()` updates, and assign complete summary values through individual summary properties.
