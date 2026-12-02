# Utility Modules

## Scope

This directory contains reusable Python utility modules that implement key computations for the unified compression-analysis workflow.

## Modules

### `predict_values.py`

Provides predictive functions based on precomputed coefficients and statistical bins stored in `temporal_data/`.

Main responsibilities:

- Select plausible thickness ranges for a given breast volume (`random_thickness`).
- Predict principal-component and geometric variables from volume- and thickness-derived quantities.
- Provide aggregated predictions through `predict_all`.

### `utils_image.py`

Provides image-based metric extraction from volumetric data using SimpleITK.

Main responsibilities:

- Compute breast width and height from binary or labeled masks.
- Compute total breast volume and glandular volume.
- Compute glandular tissue ratio.
- Aggregate all metrics into a single dictionary via `collecting_breast_metrics`.

### `utils_pdm.py`

Provides geometric analysis and synthetic sampling utilities linked to the ABREAST third-party model.

Main responsibilities:

- Compute volume and surface-related quantities from point-based shape representations.
- Read VTK polydata and estimate volumetric metrics.
- Generate synthetic samples and export structured feature tables with shape parameters.

## Integration Notes

- `utils_pdm.py` depends on the third-party component in `third_party/abreast/`.
- `predict_values.py` expects the intermediate resources in `temporal_data/` to exist with stable structure.
- These modules are designed for script and notebook use in research pipelines, not as a packaged public API.
