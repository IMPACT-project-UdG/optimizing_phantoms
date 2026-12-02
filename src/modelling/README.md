# Biomechanical model extraction with Jupyter Lab

This folder contains the Docker setup needed to build the biomechanical model extraction pipeline and run Jupyter Lab in the same environment.

## Quick start with Docker Compose

From the repository root:

```bash
docker compose -f src/modelling/docker-compose.yml up --build
```

Then open the browser at:

```text
http://localhost:8888/lab
```

The repository root is mounted inside the container at `/workspace`, so notebooks such as `analysis_notebook.ipynb` and `comparison.ipynb` are available from the host machine and from inside the container.

## Manual start with Docker

Build the image from the repository root:

```bash
docker build -t biomechanical-modeling -f src/modelling/Dockerfile src/modelling
```

Run it and expose Jupyter Lab on port 8888:

```bash
docker run --rm -it \
  -p 8888:8888 \
  -v "$PWD:/workspace" \
  -v "$PWD/Data:/data" \
  --name biomechanical-modeling \
  biomechanical-modeling
```

If you want to use the container only for batch extraction and not for notebooks, override the default command:

```bash
docker run --rm -it \
  -v "$PWD:/workspace" \
  -v "$PWD/Data:/data" \
  --entrypoint bash \
  biomechanical-modeling
```

## Notes

- The code built in the container is available under `/home/Model-Extraction`.
- The model-generation script is available at `/home/getBiomechanicalModelsFromCTSegmentations.py`.
- Data folders are mounted in `/data` for convenience when the segmentation files are stored on the host machine.
