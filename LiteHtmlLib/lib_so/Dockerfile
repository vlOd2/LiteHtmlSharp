FROM gcc:latest

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        cmake \
        nano \
        dos2unix \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
