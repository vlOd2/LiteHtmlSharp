#!/bin/bash
#
# Build liblitehtml.so for Linux
#
# Usage:
#   ./build.sh              # Build for current architecture
#   ./build.sh --install    # Build and install to runtimes directory
#
# For cross-compilation to ARM64 from x64:
#   CC=aarch64-linux-gnu-gcc CXX=aarch64-linux-gnu-g++ ./build.sh
#
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/build"
INSTALL_FLAG=0

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --install)
            INSTALL_FLAG=1
            shift
            ;;
        --clean)
            rm -rf "$BUILD_DIR"
            echo "Cleaned build directory"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Detect architecture
if [[ -n "${TARGET_ARCH:-}" ]]; then
    ARCH_NAME="$TARGET_ARCH"
elif [[ "${CXX:-}" == *aarch64* ]]; then
    ARCH_NAME="arm64"
else
    ARCH=$(uname -m)
    case $ARCH in
        x86_64)
            ARCH_NAME="x64"
            ;;
        aarch64|arm64)
            ARCH_NAME="arm64"
            ;;
        *)
            echo "Unsupported architecture: $ARCH"
            exit 1
            ;;
    esac
fi

echo "========================================"
echo "Building liblitehtml.so for Linux $ARCH_NAME"
echo "========================================"

# Create build directory
mkdir -p "$BUILD_DIR"

# Configure and build through the unified LiteHtmlLib CMake project
cmake -S "$SCRIPT_DIR/.." -B "$BUILD_DIR" \
    -DCMAKE_BUILD_TYPE=Release \
    -DTARGET_ARCH="$ARCH_NAME"
cmake --build "$BUILD_DIR" --parallel "$(nproc)"

# Install if requested
if [[ "$INSTALL_FLAG" == "1" ]]; then
    cmake --install "$BUILD_DIR"
    echo ""
    echo "Installed to: $SCRIPT_DIR/../../runtimes/linux-$ARCH_NAME/native/"
fi

echo ""
echo "Build complete: $BUILD_DIR/liblitehtml.so"
ls -la "$BUILD_DIR/liblitehtml.so"
