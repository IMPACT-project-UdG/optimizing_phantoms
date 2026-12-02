# temporal_data

## Purpose

This directory stores intermediate and derived artifacts used by predictive components of the framework. These files are treated as reproducible model resources rather than raw input data.

## Contents

- `coefficients.npy`: Serialized regression and transformation coefficients used by `src/utils/predict_values.py` to infer latent and geometric variables.
- `volume_bins.npy`: Discrete bin edges for stratifying breast volume values.
- `summary_table.csv`: Statistical summary values (for example, min/max thickness ranges) per volume bin.
- `pca-Information.csv`: PCA-related metadata and supporting tabular information for analysis.

## Operational Role

The files in this folder enable deterministic loading of precomputed model parameters and support quick prediction of derived values without recomputing all upstream statistics.

## Usage Notes

- Keep file names and relative paths stable unless corresponding code in `src/utils/predict_values.py` is updated.
- Regenerated artifacts should replace existing files only after validation and documentation of the generation procedure.
- Any schema changes should be documented in the project-level and component-level changelogs where applicable.
