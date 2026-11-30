#!/usr/bin/env python3
"""Configure and build LiteHtmlLib for Windows or Linux."""

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


SOURCE_DIR = Path(__file__).resolve().parent


def command_exists(name):
    return shutil.which(name) is not None


def run(command):
    print("+", subprocess.list2cmdline([str(part) for part in command]), flush=True)
    subprocess.run(command, check=True)


def windows_configuration(toolchain, arch):
    arch_settings = {
        "x64": ("x64", "x86_64-pc-windows-msvc", "x86_64-w64-mingw32"),
        "x86": ("Win32", "i686-pc-windows-msvc", "i686-w64-mingw32"),
        "arm64": ("ARM64", "aarch64-pc-windows-msvc", "aarch64-w64-mingw32"),
    }
    if arch not in arch_settings:
        raise ValueError(f"Unsupported Windows architecture: {arch}")

    msvc_arch, clang_target, mingw_prefix = arch_settings[arch]
    toolchain = toolchain or ("msvc" if command_exists("cl.exe") else "clang")
    if toolchain not in ("msvc", "clang"):
        raise ValueError(f"Unsupported Windows toolchain: {toolchain}")

    configure = ["cmake", "-S", str(SOURCE_DIR)]
    if toolchain == "msvc":
        if command_exists("cl.exe"):
            generator = "Ninja" if command_exists("ninja.exe") else "NMake Makefiles"
            configure += ["-G", generator, "-DCMAKE_BUILD_TYPE=Release"]
        else:
            configure += ["-A", msvc_arch]
        configure += [f"-DTARGET_ARCH={arch}"]
    else:
        generator = "Ninja" if command_exists("ninja.exe") else "MinGW Makefiles"
        configure += ["-G", generator, "-DCMAKE_BUILD_TYPE=Release", f"-DTARGET_ARCH={arch}"]

        if command_exists("clang.exe") and command_exists("clang++.exe"):
            c_compiler = shutil.which("clang.exe")
            cxx_compiler = shutil.which("clang++.exe")
            target_flags = f"--target={clang_target}"
            configure += [
                f"-DCMAKE_C_COMPILER={c_compiler}",
                f"-DCMAKE_CXX_COMPILER={cxx_compiler}",
                f"-DCMAKE_C_FLAGS={target_flags}",
                f"-DCMAKE_CXX_FLAGS={target_flags}",
            ]
        else:
            c_compiler = shutil.which(f"{mingw_prefix}-clang.exe")
            cxx_compiler = shutil.which(f"{mingw_prefix}-clang++.exe")
            if not c_compiler or not cxx_compiler:
                raise RuntimeError(
                    "Could not find clang.exe/clang++.exe or "
                    f"{mingw_prefix}-clang.exe/{mingw_prefix}-clang++.exe in PATH"
                )
            configure += [
                "-DCMAKE_SYSTEM_NAME=Windows",
                f"-DCMAKE_C_COMPILER={c_compiler}",
                f"-DCMAKE_CXX_COMPILER={cxx_compiler}",
            ]

    return configure


def linux_architecture(requested_arch):
    if requested_arch:
        arch = requested_arch.lower()
    elif os.environ.get("TARGET_ARCH"):
        arch = os.environ["TARGET_ARCH"].lower()
    elif "aarch64" in os.environ.get("CXX", "").lower():
        arch = "arm64"
    else:
        machine = platform.machine().lower()
        arch = {"x86_64": "x64", "amd64": "x64", "aarch64": "arm64", "arm64": "arm64"}.get(machine)

    if arch not in ("x64", "arm64"):
        raise ValueError(f"Unsupported Linux architecture: {arch or platform.machine()}")
    return arch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain", choices=("msvc", "clang"), help="Windows toolchain (auto-detected by default)")
    parser.add_argument("--arch", help="Target architecture (defaults to the native architecture)")
    parser.add_argument("--clean", action="store_true", help="Remove the build directory and exit")
    parser.add_argument("--clean-build", action="store_true", help="Remove the build directory and run a fresh build")
    args = parser.parse_args()

    if sys.platform == "win32":
        platform_name = "win"
        arch = (args.arch or "x64").lower()
        configure = windows_configuration(args.toolchain, arch)
    elif sys.platform.startswith("linux"):
        if args.toolchain:
            parser.error("--toolchain is only supported on Windows")
        platform_name = "linux"
        arch = linux_architecture(args.arch)
        configure = [
            "cmake",
            "-S",
            str(SOURCE_DIR),
            "-DCMAKE_BUILD_TYPE=Release",
            f"-DTARGET_ARCH={arch}",
        ]
    else:
        parser.error(f"Unsupported platform: {sys.platform}")

    build_dir = SOURCE_DIR / "builds" / f"{platform_name}-{arch}"
    if args.clean or args.clean_build:
        if build_dir.exists():
            shutil.rmtree(build_dir)
        print(f"Cleaned build directory: {build_dir}")
        if args.clean:
            return

    build_dir.parent.mkdir(parents=True, exist_ok=True)
    configure[configure.index("-S") + 2 : configure.index("-S") + 2] = ["-B", str(build_dir)]
    run(configure)
    run(["cmake", "--build", str(build_dir), "--config", "Release", "--parallel"])
    run(["cmake", "--install", str(build_dir), "--config", "Release"])

    print(f"Build complete: {build_dir}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(getattr(error, "returncode", 1) or 1)
