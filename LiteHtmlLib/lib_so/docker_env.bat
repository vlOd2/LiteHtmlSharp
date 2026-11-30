@echo off
pushd %~dp0
docker build -t litehtmllib-dev .
docker run --rm -it -v ../../:/workspace litehtmllib-dev bash
popd
