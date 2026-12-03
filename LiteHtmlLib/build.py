#!/usr/bin/env python3
"""Configure and build LiteHtmlLib for Windows or Linux targets using MSVC and Zig."""

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent
TOOLCHAIN_FILE = SOURCE_DIR / "zig-toolchain.cmake"
ARCHITECTURES = ("x86", "x64", "arm64")
SUPPORTED_TARGETS = {
    ("windows", "x86"),
    ("windows", "x64"),
    ("windows", "arm64"),
    ("linux", "x64"),
    ("linux", "arm64"),
}


def run(command, env=None):
    print("+", subprocess.list2cmdline([str(part) for part in command]), flush=True)
    subprocess.run(command, check=True, env=env)


def require_zig():
    zig = shutil.which("zig")
    if zig is None:
        raise RuntimeError(
            "Zig is required for Linux targets but was not found on PATH"
        )

    version = subprocess.run(
        [zig, "version"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    print(f"Using Zig {version} ({zig})")


def msvc_environment(arch):
    program_files = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    vswhere = Path(program_files) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if not vswhere.is_file():
        raise RuntimeError(f"Could not find Visual Studio locator: {vswhere}")

    installation = subprocess.run(
        [
            str(vswhere),
            "-latest",
            "-products",
            "*",
            "-requires",
            "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
            "-property",
            "installationPath",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if not installation:
        raise RuntimeError("Visual Studio with the C++ build tools is required for Windows targets")

    vcvarsall = Path(installation) / "VC" / "Auxiliary" / "Build" / "vcvarsall.bat"
    if not vcvarsall.is_file():
        raise RuntimeError(f"Could not find Visual Studio environment setup: {vcvarsall}")

    target_arch = {
        "x86": "x64_x86",
        "x64": "x64",
        "arm64": "x64_arm64",
    }[arch]
    setup_env = os.environ.copy()
    setup_env["PATH"] = f"{vswhere.parent}{os.pathsep}{setup_env.get('PATH', '')}"
    result = subprocess.run(
        f'call "{vcvarsall}" {target_arch} >nul && set',
        shell=True,
        env=setup_env,
        capture_output=True,
        text=True,
        encoding="mbcs",
        errors="replace",
    )
    if result.returncode:
        raise RuntimeError(f"Failed to initialize MSVC environment: {result.stderr.strip()}")

    env = os.environ.copy()
    for line in result.stdout.splitlines():
        key, separator, value = line.partition("=")
        if separator and key:
            env[key] = value

    tools_install = env.get("VCToolsInstallDir")
    if not tools_install:
        raise RuntimeError("Visual Studio did not set VCToolsInstallDir")
    tools_dir = Path(tools_install)
    compiler = tools_dir / "bin" / "Hostx64" / arch / "cl.exe"
    if not compiler.is_file():
        raise RuntimeError(
            f"MSVC {arch} compiler is not installed ({compiler}); "
            f"add the {arch} C++ build tools in Visual Studio Installer"
        )
    return env


def host_target():
    system = platform.system().lower()
    if system not in ("windows", "linux"):
        raise ValueError(f"Unsupported host operating system: {system}")

    machine = platform.machine().lower()
    architecture = {
        "i386": "x86",
        "i686": "x86",
        "x86": "x86",
        "x86_64": "x64",
        "amd64": "x64",
        "aarch64": "arm64",
        "arm64": "arm64",
    }.get(machine)
    if architecture is None:
        raise ValueError(f"Unsupported host architecture: {machine}")
    return system, architecture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--os", choices=("windows", "linux"), help="Target operating system")
    parser.add_argument("--arch", choices=ARCHITECTURES, help="Target architecture")
    parser.add_argument("--clean", action="store_true", help="Remove the target build directory and exit")
    parser.add_argument("--clean-build", action="store_true", help="Clean and rebuild the target")
    parser.add_argument("--config-only", action="store_true", help="Configure without building or installing")
    parser.add_argument("--build-only", action="store_true", help="Build without installing")
    args = parser.parse_args()

    default_os, default_arch = host_target() if args.os is None or args.arch is None else (None, None)
    target_os = args.os or default_os
    target_arch = args.arch or default_arch
    if (target_os, target_arch) not in SUPPORTED_TARGETS:
        parser.error(f"Unsupported target: {target_os}-{target_arch}")

    build_dir = SOURCE_DIR / "builds" / f"{target_os}-{target_arch}"
    if args.clean or args.clean_build:
        if build_dir.exists():
            shutil.rmtree(build_dir)
        print(f"Cleaned build directory: {build_dir}")
        if args.clean:
            return

    host_os = platform.system().lower()
    if target_os == "windows" and host_os != "windows":
        parser.error(
            "Windows targets require a Windows host with Visual Studio; "
            "Windows cross-compiling with Zig is not verified"
        )

    build_env = None
    configure = [
        "cmake",
        "-S",
        str(SOURCE_DIR),
        "-B",
        str(build_dir),
        "-G",
        "Ninja",
        f"-DLITEHTML_TARGET_ARCH={target_arch}",
        "-DCMAKE_BUILD_TYPE=Release",
    ]

    if target_os == "windows" and host_os == "windows":
        build_env = msvc_environment(target_arch)
        configure.extend([
            "-DCMAKE_C_COMPILER=cl.exe",
            "-DCMAKE_CXX_COMPILER=cl.exe",
            "-DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded$<$<CONFIG:Debug>:Debug>",
        ])
    else:
        require_zig()
        configure.extend([
            f"-DCMAKE_TOOLCHAIN_FILE={TOOLCHAIN_FILE}",
            f"-DLITEHTML_TARGET_OS={target_os}",
        ])

    run(configure, env=build_env)

    if args.config_only:
        return

    run(["cmake", "--build", str(build_dir), "--parallel"], env=build_env)
    print(f"Build complete: {build_dir}")

    if not args.build_only:
        run(["cmake", "--install", str(build_dir)], env=build_env)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(getattr(error, "returncode", 1) or 1)
