#!/bin/bash
################################################################################
# Setup Third-Party Libraries
#
# This script clones the independent third-party repositories into the
# third_party/ directory with the correct branch/tag configurations.
#
# Usage: ./scripts/setup_third_party.sh
################################################################################

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
THIRD_PARTY_DIR="$PROJECT_ROOT/third_party"

echo -e "${GREEN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}Third-Party Libraries Setup${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo "Project root: $PROJECT_ROOT"
echo "Target directory: $THIRD_PARTY_DIR"
echo ""

# Create third_party directory if it doesn't exist
mkdir -p "$THIRD_PARTY_DIR"

# ============================================================================
# ABREAST - Generative Compressed Breast Shape Model
# ============================================================================

echo -e "${YELLOW}[1/2] Setting up ABREAST...${NC}"

ABREAST_DIR="$THIRD_PARTY_DIR/abreast"

if [ -d "$ABREAST_DIR" ]; then
    echo "⚠️  ABREAST directory already exists: $ABREAST_DIR"
    read -p "Do you want to skip (s), remove and re-clone (r), or update (u)? [s/r/u] " -n 1 -r
    echo ""
    case $REPLY in
        r)
            echo "Removing existing ABREAST directory..."
            rm -rf "$ABREAST_DIR"
            ;;
        u)
            echo "Updating ABREAST repository..."
            cd "$ABREAST_DIR"
            git fetch origin
            git checkout main
            cd - > /dev/null
            echo -e "${GREEN}✓ ABREAST updated${NC}"
            ;;
        s|*)
            echo -e "${GREEN}✓ Skipping ABREAST${NC}"
            ;;
    esac
fi

if [ ! -d "$ABREAST_DIR" ]; then
    echo "Cloning ABREAST repository..."
    git clone git@github.com:IMPACT-project-UdG/abreast-modified.git "$ABREAST_DIR"
    cd "$ABREAST_DIR"
    git checkout main
    cd - > /dev/null
    echo -e "${GREEN}✓ ABREAST cloned and configured${NC}"
fi

# ============================================================================
# NiftySim - Biomechanical Simulation Engine
# ============================================================================

echo -e "${YELLOW}[2/2] Setting up NiftySim...${NC}"

NIFTYSIM_DIR="$THIRD_PARTY_DIR/niftysim"

if [ -d "$NIFTYSIM_DIR" ]; then
    echo "⚠️  NiftySim directory already exists: $NIFTYSIM_DIR"
    read -p "Do you want to skip (s), remove and re-clone (r), or update (u)? [s/r/u] " -n 1 -r
    echo ""
    case $REPLY in
        r)
            echo "Removing existing NiftySim directory..."
            rm -rf "$NIFTYSIM_DIR"
            ;;
        u)
            echo "Updating NiftySim repository..."
            cd "$NIFTYSIM_DIR"
            git fetch origin
            git checkout migration/ubuntu22-vtk91-stable
            cd - > /dev/null
            echo -e "${GREEN}✓ NiftySim updated${NC}"
            ;;
        s|*)
            echo -e "${GREEN}✓ Skipping NiftySim${NC}"
            ;;
    esac
fi

if [ ! -d "$NIFTYSIM_DIR" ]; then
    echo "Cloning NiftySim repository (requires SSH key)..."
    git clone git@github.com:IMPACT-project-UdG/niftysim_migration_stable.git "$NIFTYSIM_DIR"
    cd "$NIFTYSIM_DIR"
    git checkout migration/ubuntu22-vtk91-stable
    cd - > /dev/null
    echo -e "${GREEN}✓ NiftySim cloned and configured${NC}"
fi

# ============================================================================
# Summary
# ============================================================================

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo "Third-party libraries installed:"
echo "  ✓ ABREAST: $ABREAST_DIR"
echo "  ✓ NiftySim: $NIFTYSIM_DIR"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo ""
echo "1. Install Python dependencies:"
echo "   cd $PROJECT_ROOT"
echo "   pip install ."
echo ""
echo "2. (Optional) Build NiftySim:"
echo "   cd $NIFTYSIM_DIR"
echo "   mkdir build && cd build"
echo "   cmake -DCMAKE_BUILD_TYPE=Release .."
echo "   make -j\$(nproc)"
echo "   make install"
echo ""
echo "For more information, see: $PROJECT_ROOT/README.md"
echo ""
