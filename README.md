# Optimizing Compression Unified Framework

## Overview

This repository provides an integrated computational framework for breast-compression analysis, synthetic shape generation, feature extraction, and downstream experimentation. It combines:

- Third-party scientific shape generation assets.
- Utility modules for image-derived metrics and geometric analysis.
- Intermediate temporal artifacts used by predictive models.
- Notebooks for exploration, validation, and iterative research workflows.

The objective is to support reproducible technical and scientific development aligned with digital breast imaging studies.

## Repository Structure

- `Data/`: Input data resources and generated compressed or uncompressed image volumes (NRRD format).
- `src/utils/`: Reusable Python utilities for metrics extraction, prediction, and parametric data generation.
- `src/modelling/`: Dockerized biomechanical model extraction workflow with Jupyter Lab support.
- `src/visualization/`: Visualization-oriented modules and scripts.
- `temporal_data/`: Intermediate model artifacts (coefficients, bins, and statistical summaries) consumed by utility functions.
- `third_party/abreast/`: Upstream `abreast-generator` third-party repository integrated for synthetic breast-shape generation.
- `third_party/niftysim/`: NiftySim biomechanical simulation engine (modernized for CUDA 13, VTK 9.x, GCC 13+).
- `analysis_notebook.ipynb` and `notebook.ipynb`: Interactive notebooks for research analysis and prototyping.

## Core Workflow

1. Acquire or reference image volumes and supporting data in `Data/`.
2. Extract quantitative metrics using utilities from `src/utils/utils_image.py`.
3. Generate or analyze synthetic shape data using third-party and local tools (`third_party/abreast/` and `src/utils/utils_pdm.py`).
4. Apply predictive relationships using temporal artifacts in `temporal_data/` through `src/utils/predict_values.py`.
5. Validate and visualize results in notebooks and visualization modules.

## Dependencies

Primary Python dependencies are defined in `pyproject.toml`, including numerical, imaging, and geometric processing libraries (for example, NumPy, Pandas, SimpleITK, and VTK).

For environment setup:

1. Install the base dependencies with `pip install .`.
2. Install notebook extras with `pip install .[notebook]` when interactive analysis is needed.
3. `requirements.txt` may be retained for compatibility workflows, but `pyproject.toml` is the canonical dependency source.
4. For the biomechanical model extraction pipeline and Jupyter Lab in a container, follow the instructions in `src/modelling/README.md`.

## Third-Party Libraries Setup

The project integrates two independent scientific libraries maintained in separate GitHub repositories. To set up the complete environment, clone these repositories into the `third_party/` directory:

### ABREAST - Generative Compressed Breast Shape Model

**Purpose**: Synthetic breast shape generation using anatomically-driven parametric models.

```bash
# Clone ABREAST repository
git clone git@github.com:IMPACT-project-UdG/abreast-modified.git third_party/abreast
cd third_party/abreast
git checkout main
```

**Reference**: 
- Repository: [`github.com/IMPACT-project-UdG/abreast-modified`](https://github.com/IMPACT-project-UdG/abreast-modified)
- Original Publication: Pinto et al., Med Phys (2022), DOI: 10.1002/mp.16133
- Documentation: `third_party/abreast/README.md` and `third_party/abreast/CHANGELOG.md`

### NiftySim - Biomechanical Simulation Engine

**Purpose**: Finite Element Method (FEM) simulation engine for breast tissue biomechanics (modernized for CUDA 13, VTK 9.x, GCC 13+).

```bash
# Clone NiftySim repository (requires C++ build environment)
git clone git@github.com:IMPACT-project-UdG/niftysim_migration_stable.git third_party/niftysim
cd third_party/niftysim
git checkout migration/ubuntu22-vtk91-stable
```

**Requirements**:
- Ubuntu 24.04 LTS or compatible
- GCC/G++ 13.3.0+
- CUDA 12.6.1+ (or 13.x)
- VTK 9.1+
- CMake 3.28.3+

**Reference**:
- Repository: [`github.com/IMPACT-project-UdG/niftysim_migration_stable`](https://github.com/IMPACT-project-UdG/niftysim_migration_stable)
- Original Authors: Zeike Taylor, Stian Johnsen (UCL/CMIC)
- Documentation: `third_party/niftysim/README.md` and `third_party/niftysim/CHANGELOG.md`
- Modernization Details: `third_party/niftysim/PORTING_GCC11.md` (30 compatibility patches)

**Build Instructions**:
```bash
cd third_party/niftysim
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
make -j$(nproc)
make install
```

### Quick Setup Script

Alternatively, clone both repositories with a single command:

```bash
# From the project root directory
./scripts/setup_third_party.sh
```

or manually:

```bash
git clone git@github.com:IMPACT-project-UdG/abreast-modified.git third_party/abreast
git clone git@github.com:IMPACT-project-UdG/niftysim_migration_stable.git third_party/niftysim
cd third_party/niftysim && git checkout migration/ubuntu22-vtk91-stable
```

## Reproducibility and Documentation

- Third-party provenance and local adaptation history for ABREAST are documented in `third_party/abreast/README.md` and `third_party/abreast/CHANGELOG.md`.
- NiftySim modernization and build instructions are in `third_party/niftysim/README.md` and `third_party/niftysim/PORTING_GCC11.md`.
- Intermediate statistical artifacts are described in `temporal_data/README.md`.
- Utility module responsibilities are documented in `src/utils/README.md`.

## Citation and Attribution

When scientific outputs rely on the integrated ABREAST model, the original upstream publication and authors must be cited. See `third_party/abreast/README.md` for details.
