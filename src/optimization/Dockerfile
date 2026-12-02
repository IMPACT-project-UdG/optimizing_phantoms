# FROM nvidia/cuda:11.7.0-devel-ubuntu26.04
FROM nvidia/cuda:12.6.1-devel-ubuntu22.04
# FROM nvidia/cuda:13.4.3-devel-ubuntu24.04
# FROM nvidia/cuda:13.4.3-devel-ubuntu26.04

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC
# RUN apt-get install -y tzdata

RUN set -ex;		 
RUN apt-get update; 	
RUN apt-get install -y build-essential gcc g++ wget git curl
RUN apt-get install -y libx11-dev libxt-dev libxext-dev libxrender-dev
RUN apt-get install -y libgl1-mesa-dev mesa-common-dev libglu1-mesa-dev freeglut3-dev
RUN apt-get install -y libssl-dev openssl;
RUN apt-get install -y tcl tk

RUN apt-get install -y cmake
RUN apt-get install -y qtbase5-dev qtchooser qt5-qmake qtbase5-dev-tools
RUN apt-get install -y vtk9 libvtk9-dev

# Install python
RUN apt-get install -y python3 python3-pip python3-dev

## copy optimization code
COPY ./ /home/optimization/
RUN pip3 install --no-cache-dir -r /home/optimization/requirements.txt

## copy niftysim
# RUN cd /home/
#RUN git clone -b migration/ubuntu22-vtk91-stable git@github.com:IMPACT-project-UdG/niftysim_migration_stable.git

# COPY ./niftysim /home/niftysim/
# RUN mkdir -p /home/niftysim/build/
RUN cd /home/optimization/niftysim/build/ 

RUN cmake -S /home/optimization/niftysim \
          -B /home/optimization/niftysim/build \
          -G "Unix Makefiles"  \
          -DUSE_VIZ=ON   \
          -DUSE_CUDA=ON   \
          -DUSE_NAMESPACE_STD=ON   \
          -DUSE_GPU_GP_CONTACT=OFF   \
          -DTLED_USE_TEXTURE_OBJECTS=ON \
          -DSET_CUDA_ARCH=70 \
          -DCUDA_SDK_COMMON_INCLUDE_DIR="/home/optimization/niftysim/cuda samples/Common" 

RUN make -C /home/optimization/niftysim/build/

