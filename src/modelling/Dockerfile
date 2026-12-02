FROM ubuntu:26.04
LABEL authors="eloygarcia"

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC
ENV PATH=/home/my-venv/bin:${PATH}
ENV PYTHONPATH=/workspace
WORKDIR /workspace

RUN set -eux; \
  apt-get update; \
  apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    libcgal-dev \
    libgmp-dev \
    libgdcm-dev \
    libgdcm-tools \
    libfftw3-dev \
    libgl1-mesa-dev \
    libinsighttoolkit5-dev \
    libmpfr-dev \
    libvtk9-dev \
    python3 \
    python3-pip \
    python3-setuptools \
    python3-wheel \
    python3.14-venv \
    tcl-dev \
    tk-dev \
    ; \
  rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /home/my-venv
COPY ./requirements.txt /home/requirements.txt
RUN /home/my-venv/bin/python3 -m pip install --no-cache-dir -r /home/requirements.txt \
  "jupyterlab>=4.0" "ipykernel>=6.0"

COPY ./getBiomechanicalModelsFromCTSegmentations.py /home/getBiomechanicalModelsFromCTSegmentations.py

## Copying Model-Extraction source code
COPY ./Model-Extraction-source/ /home/Model-Extraction-source/

## Building Model-Extraction source code
RUN cmake -S /home/Model-Extraction-source -B /home/Model-Extraction -G "Unix Makefiles" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCGAL_ImageIO_USE_ZLIB=ON && \
  cmake --build /home/Model-Extraction -j"$(nproc)"

EXPOSE 8888
VOLUME ["/workspace", "/data"]

CMD ["bash", "-lc", "jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root --ServerApp.token='' --ServerApp.password='' --ServerApp.allow_origin='*'"]