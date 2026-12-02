# Third-Party Libraries Installation Guide

This guide provides detailed instructions for setting up the independent third-party libraries used by the **Optimizing Compression Unified Framework**.

## Overview

The project maintains two scientific libraries in separate GitHub repositories to allow independent versioning, maintenance, and distribution:

1. **ABREAST** - Generative Compressed Breast Shape Model (Python)
2. **NiftySim** - Biomechanical Simulation Engine (C++ / CUDA)

## Quick Setup

The fastest way to set up both libraries is using the provided setup script:

```bash
cd /path/to/optimizingCompression_unifiedFramework
./scripts/setup_third_party.sh
```

This script will:
- Clone ABREAST from GitHub (HTTPS)
- Clone NiftySim from GitHub (SSH)
- Checkout the correct branches
- Handle existing directories gracefully

## Detailed Setup

### ABREAST - Generative Compressed Breast Shape Model

#### Purpose
Generative model for creating synthetic compressed breast shapes using anatomically-driven parametric representations.

#### Installation

**Option 1: Using the setup script (recommended)**
```bash
./scripts/setup_third_party.sh
```

**Option 2: Manual clone**
```bash
git clone https://github.com/eloygarcia/abreast-modified.git third_party/abreast
cd third_party/abreast
git checkout main
```

#### Verification
```bash
cd third_party/abreast
ls -la
# Should show: README.md, CHANGELOG.md, .gitignore, source code, tests, etc.
```

#### Dependencies
ABREAST uses standard Python scientific packages (NumPy, Pandas, SimpleITK). These are included in the main project's `pyproject.toml`.

#### Documentation
- **README**: `third_party/abreast/README.md` - Architecture, usage, and original publication
- **CHANGELOG**: `third_party/abreast/CHANGELOG.md` - Version history and integration notes
- **Original Source**: [UCL/CMIC/abreast-generator](https://github.com/UCL/abreast-generator)

#### Citation
When using ABREAST in scientific outputs, cite:

> Pinto, M.C., Michielsen, K., Biniazan, R., Kappler, S., & Sechopoulos, I. (2022). 
> Generative model of realistic whole breast ultrasound images. 
> *Medical Physics*, 49(2), 707-721. https://doi.org/10.1002/mp.16133

### NiftySim - Biomechanical Simulation Engine

#### Purpose
Finite Element Method (FEM) biomechanical simulator for breast tissue deformation modeling. This version is modernized for contemporary hardware and software stacks.

#### Prerequisites

Before cloning NiftySim, ensure your system meets these requirements:

**Operating System**
- Ubuntu 24.04 LTS (recommended)
- Ubuntu 22.04 LTS or newer
- Other Linux distributions with compatible toolchains

**Build Tools**
- GCC/G++ 13.3.0 or later
- CMake 3.28.3 or later
- Git

**Dependencies**
- CUDA 12.6.1+ (12.x recommended) or CUDA 13.x
- VTK 9.1 (or VTK 9.0+)
- Standard C++ development libraries

**GPU** (optional but recommended)
- NVIDIA GPU with Compute Capability 7.0+ (Volta, Ampere, Hopper)
- CUDA-capable driver installed

#### Installation

**Option 1: Using the setup script (recommended)**
```bash
./scripts/setup_third_party.sh
```

**Option 2: Manual clone (requires SSH key configured)**
```bash
git clone git@github.com:eloygarcia/niftysim.git third_party/niftysim
cd third_party/niftysim
git checkout migration/ubuntu22-vtk91-stable
```

**Option 3: Manual clone via HTTPS**
```bash
# Note: SSH is recommended but HTTPS is available
git clone https://github.com/eloygarcia/niftysim.git third_party/niftysim
cd third_party/niftysim
git checkout migration/ubuntu22-vtk91-stable
```

#### Build Instructions

After cloning, build NiftySim:

```bash
cd third_party/niftysim
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda ..
make -j$(nproc)
make install
```

**Build Options**
```bash
# With verbose output
cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_VERBOSE_MAKEFILE=ON ..

# With specific CUDA compute capability
cmake -DCMAKE_BUILD_TYPE=Release -DCUDA_ARCH="80" ..  # for Ampere (RTX 30-series)

# Without CUDA (CPU-only, slower)
cmake -DCMAKE_BUILD_TYPE=Release -DENABLE_CUDA=OFF ..
```

#### Verification
```bash
cd third_party/niftysim/build
# Check if build completed successfully
ls -la bin/     # Should contain executable binaries
ls -la lib/     # Should contain compiled libraries
```

#### Documentation
- **README**: `third_party/niftysim/README.md` - Architecture, features, and usage
- **CHANGELOG**: `third_party/niftysim/CHANGELOG.md` - Version history (v1.1.0 modernized, v1.0.0 original)
- **Modernization Details**: `third_party/niftysim/PORTING_GCC11.md` - 30 compatibility patches for CUDA 13 / VTK 9 / GCC 13+
- **Original Source**: [UCL/CMIC/NiftySim](https://github.com/UCL/CMIC-Niftysim)

#### Troubleshooting

**CUDA not found**
```bash
# Verify CUDA installation
nvcc --version

# If not found, specify CUDA root:
cmake -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda-12.6 ..
```

**VTK version mismatch**
```bash
# Check VTK version
pkg-config --modversion vtk

# If 8.x, upgrade to 9.1+
sudo apt-get install libvtk9-dev
```

**GCC version too old**
```bash
# Check GCC version
gcc --version

# Update if needed (requires GCC 13+)
sudo apt-get install gcc-13 g++-13
export CC=gcc-13 CXX=g++-13
```

#### Citation
When using NiftySim, cite the original authors:

> Taylor, Z.A., Johnsen, S.F., et al. (2017).
> NiftySim: A GPU-accelerated finite element method simulation framework.
> Department of Medical Physics and Bioengineering, University College London.

## Directory Structure

After successful installation, your `third_party/` directory should look like:

```
third_party/
├── abreast/
│   ├── .git/
│   ├── .gitignore
│   ├── README.md
│   ├── CHANGELOG.md
│   ├── src/
│   ├── tests/
│   └── [other files]
│
└── niftysim/
    ├── .git/
    ├── .gitignore
    ├── README.md
    ├── CHANGELOG.md
    ├── PORTING_GCC11.md
    ├── src/
    ├── build/
    ├── CMakeLists.txt
    └── [other files]
```

## Integration with Main Project

The main project uses these libraries as follows:

**ABREAST Integration**
```python
# In src/utils/utils_pdm.py
from third_party.abreast.generators import CompressedBreastShapeGenerator
```

**NiftySim Integration**
```python
# In src/optimization/aux/
# Calls NiftySim binaries for FEM simulation
subprocess.run(['third_party/niftysim/build/bin/niftysim', ...])
```

## Updating Libraries

To update either library to the latest version:

```bash
# Using setup script
./scripts/setup_third_party.sh
# Select 'u' (update) when prompted

# Manual update
cd third_party/abreast
git fetch origin main
git pull origin main

cd ../niftysim
git fetch origin migration/ubuntu22-vtk91-stable
git pull origin migration/ubuntu22-vtk91-stable
```

## License Information

**ABREAST**
- Software License: MIT
- Data License: CC-BY-4.0
- Original Authors: Marta C. Pinto, Koen Michielsen, Ramyar Biniazan, Steffen Kappler, Ioannis Sechopoulos

**NiftySim**
- License: BSD 2-Clause
- Original Authors: Zeike Taylor, Stian Johnsen (UCL/CMIC)
- Modernization: eloygarcia (2026)

## Support and Issues

### ABREAST Issues
- Report issues: [github.com/eloygarcia/abreast-modified/issues](https://github.com/eloygarcia/abreast-modified/issues)
- Original repository: [github.com/UCL/abreast-generator](https://github.com/UCL/abreast-generator)

### NiftySim Issues
- Report issues: [github.com/eloygarcia/niftysim/issues](https://github.com/eloygarcia/niftysim/issues)
- Original repository: [github.com/UCL/CMIC-Niftysim](https://github.com/UCL/CMIC-Niftysim)

## Related Documentation

- Main project README: `README.md`
- Project structure: `PROJECT_STRUCTURE_ANALYSIS.md`
- Dependencies guide: `DEPENDENCIES_AND_TOOLS.md`
- .gitignore reference: `GITIGNORE_QUICK_REFERENCE.txt`
