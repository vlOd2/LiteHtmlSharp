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

def host_architecture(windows):
    machine = platform.machine()
    arch = {
        "i386": "x86",
        "i686": "x86",
        "x86": "x86",
        "x86_64": "x64",
        "amd64": "x64",
        "aarch64": "arm64",
        "arm64": "arm64"
    }.get(machine.lower())
    if windows and arch not in ("x86", "x64", "arm64"):
        raise ValueError(f"Unsupported Windows architecture: {arch or machine}")
    if not windows and arch not in ("x64", "arm64"):
        raise ValueError(f"Unsupported Linux architecture: {arch or machine}")
    return arch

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

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain", choices=("msvc", "clang"), help="Toolchain (Windows only)")
    parser.add_argument("--clean", action="store_true", help="Remove the build directory and exit")
    parser.add_argument("--clean-build", action="store_true", help="Remove the build directory and run a fresh build")
    parser.add_argument("--config-only", action="store_true", help="Do not run build or install")
    parser.add_argument("--build-only", action="store_true", help="Do not run install")
    args = parser.parse_args()

    if sys.platform == "win32":
        platform_name = "win"
        arch = host_architecture(True)
        configure = windows_configuration(args.toolchain, arch)
    elif sys.platform.startswith("linux"):
        if args.toolchain:
            parser.error("--toolchain is only supported on Windows")
        platform_name = "linux"
        arch = host_architecture(False)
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
    
    if args.config_only:
        return
    
    run(["cmake", "--build", str(build_dir), "--config", "Release", "--parallel"])
    print(f"Build complete: {build_dir}")
    
    if args.build_only:
        return
    
    run(["cmake", "--install", str(build_dir), "--config", "Release"])

if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(getattr(error, "returncode", 1) or 1)
