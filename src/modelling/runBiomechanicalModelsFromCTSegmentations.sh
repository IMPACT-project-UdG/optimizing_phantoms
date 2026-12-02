#!/usr/bin/env bash
set -euo pipefail

ITKTOCGAL_BIN="/home/Model-Extraction/ItkToCGAL"

INFO_FILE="/home/data/results.csv"
BCT_BASEDIR="/home/data"
FACET_SIZE="2"
CELL_SIZE="2"
FACET_DISTANCE="2"
CELL_RADIUS_EDGE_RATIO="2"
BC_THICKNESS="2"

usage() {
    cat <<'EOF'
Usage:
  runBiomechanicalModelsFromCTSegmentations.sh \
    --info_file <csv_file> \
    --bct_basedir <segmentations_dir> \
    [--facet_size <float>] \
    [--cell_size <float>] \
    [--facet_distance <float>] \
    [--cell_radius_edge_ratio <float>] \
    [--bc_thickness <float>]

Notes:
- The CSV must contain a header column named: Sample
- For each Sample, this script expects: <bct_basedir>/<Sample>.nrrd
- Output files are created under: <bct_basedir>/<Sample>/
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --info_file)
            INFO_FILE="$2"
            shift 2
            ;;
        --bct_basedir)
            BCT_BASEDIR="$2"
            shift 2
            ;;
        --facet_size)
            FACET_SIZE="$2"
            shift 2
            ;;
        --cell_size)
            CELL_SIZE="$2"
            shift 2
            ;;
        --facet_distance)
            FACET_DISTANCE="$2"
            shift 2
            ;;
        --cell_radius_edge_ratio)
            CELL_RADIUS_EDGE_RATIO="$2"
            shift 2
            ;;
        --bc_thickness)
            BC_THICKNESS="$2"
            shift 2
            ;;
        --help|-h)
            usage
            exit 0
            ;;
        *)
            echo "Unknown argument: $1"
            usage
            exit 1
            ;;
    esac
done

if [[ -z "$INFO_FILE" || -z "$BCT_BASEDIR" ]]; then
    echo "Error: --info_file and --bct_basedir are required."
    usage
    exit 1
fi

if [[ ! -f "$INFO_FILE" ]]; then
    echo "Error: CSV file not found: $INFO_FILE"
    exit 1
fi

if [[ ! -d "$BCT_BASEDIR" ]]; then
    echo "Error: Base directory not found: $BCT_BASEDIR"
    exit 1
fi

if [[ ! -x "$ITKTOCGAL_BIN" ]]; then
    echo "Error: ItkToCGAL binary not found or not executable at: $ITKTOCGAL_BIN"
    exit 1
fi

HEADER_LINE="$(head -n 1 "$INFO_FILE" | tr -d '\r')"
SAMPLE_COL="$(awk -F',' '{for (i=1; i<=NF; i++) {gsub(/^"|"$/, "", $i); if ($i=="Sample") {print i; exit}}}' <<< "$HEADER_LINE")"

if [[ -z "$SAMPLE_COL" ]]; then
    echo "Error: CSV header does not contain a 'Sample' column."
    exit 1
fi

awk -F',' -v col="$SAMPLE_COL" 'NR > 1 {
    gsub(/\r/, "", $0)
    sample = $col
    gsub(/^"|"$/, "", sample)
    if (sample != "") print sample
}' "$INFO_FILE" | while IFS= read -r sample; do
    echo "Processing sample: $sample"

    output_dir="$BCT_BASEDIR/$sample"
    output_image="$output_dir/$sample.nrrd"
    output_mesh="$output_dir/$sample.vtk"

    if [[ -f "$output_mesh" ]]; then
        echo "  Skipping: mesh already exists: $output_mesh"
        continue
    fi

    "$ITKTOCGAL_BIN" \
        "$output_image" \
        "$output_mesh" \
        --facet_size "$FACET_SIZE" \
        --cell_size "$CELL_SIZE" \
        --facet_distance "$FACET_DISTANCE" \
        --cell_radius_edge_ratio "$CELL_RADIUS_EDGE_RATIO" \
        --bc CT \
        --bc_thickness "$BC_THICKNESS"
done

echo "Done."
