@echo off
setlocal EnableDelayedExpansion

REM
REM Build LiteHtmlLib.dll natively on Windows (clang or msvc; x64, x86, arm64)
REM
REM Usage:
REM   build-win.bat [clang^|msvc] [x64^|x86^|arm64]
REM
REM Defaults:
REM   Toolchain: msvc (if cl.exe is in PATH) or clang (if clang.exe is in PATH)
REM   Arch:      x64
REM

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

for %%I in ("%SCRIPT_DIR%\..\..") do set "REPO_ROOT=%%~fI"
set "SOURCE_DIR=%REPO_ROOT%\LiteHtmlLib\lib_dll"
set "RUNTIMES_DIR=%REPO_ROOT%\runtimes"

set "RAW_TOOLCHAIN=%~1"
set "RAW_ARCH=%~2"

if "%RAW_ARCH%"=="" set "RAW_ARCH=x64"

REM Normalize architecture
if /I "%RAW_ARCH%"=="x64" (
    set "ARCH_NAME=x64"
    set "MSVC_ARCH=x64"
    set "CLANG_TARGET=x86_64-pc-windows-msvc"
    set "MINGW_PREFIX=x86_64-w64-mingw32"
) else if /I "%RAW_ARCH%"=="x86" (
    set "ARCH_NAME=x86"
    set "MSVC_ARCH=Win32"
    set "CLANG_TARGET=i686-pc-windows-msvc"
    set "MINGW_PREFIX=i686-w64-mingw32"
) else if /I "%RAW_ARCH%"=="arm64" (
    set "ARCH_NAME=arm64"
    set "MSVC_ARCH=ARM64"
    set "CLANG_TARGET=aarch64-pc-windows-msvc"
    set "MINGW_PREFIX=aarch64-w64-mingw32"
) else (
    echo Unsupported architecture: %RAW_ARCH%
    echo Usage: %~nx0 [clang^|msvc] [x64^|x86^|arm64]
    exit /b 1
)

REM Auto-detect toolchain if not specified
if "%RAW_TOOLCHAIN%"=="" (
    where cl.exe >nul 2>&1
    if !errorlevel! equ 0 (
        set "TOOLCHAIN=msvc"
    ) else (
        set "TOOLCHAIN=clang"
    )
) else (
    set "TOOLCHAIN=%RAW_TOOLCHAIN%"
)

if /I "%TOOLCHAIN%"=="msvc" (
    set "TOOLCHAIN=msvc"
) else if /I "%TOOLCHAIN%"=="clang" (
    set "TOOLCHAIN=clang"
) else (
    echo Unsupported toolchain: %RAW_TOOLCHAIN%
    echo Usage: %~nx0 [clang^|msvc] [x64^|x86^|arm64]
    exit /b 1
)

where cmake >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: cmake not found in PATH.
    exit /b 1
)

set "BUILD_DIR=%SOURCE_DIR%\build-%TOOLCHAIN%-%ARCH_NAME%"
set "OUT_DIR=%RUNTIMES_DIR%\win-%ARCH_NAME%\native"
set "ARTIFACT_DIR=%BUILD_DIR%"

echo ========================================
echo Building LiteHtmlLib.dll (%TOOLCHAIN%, %ARCH_NAME%)
echo ========================================

if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
mkdir "%BUILD_DIR%" >nul 2>&1
mkdir "%OUT_DIR%" >nul 2>&1

if "%TOOLCHAIN%"=="msvc" (
    where cl.exe >nul 2>&1
    if !errorlevel! equ 0 (
        set "GENERATOR=Ninja"
        where ninja.exe >nul 2>&1
        if !errorlevel! neq 0 set "GENERATOR=NMake Makefiles"
        cmake -S "%SOURCE_DIR%" -B "%BUILD_DIR%" -G "!GENERATOR!" -DCMAKE_BUILD_TYPE=Release -DTARGET_ARCH=%ARCH_NAME%
    ) else (
        cmake -S "%SOURCE_DIR%" -B "%BUILD_DIR%" -A %MSVC_ARCH% -DTARGET_ARCH=%ARCH_NAME%
    )
	set "ARTIFACT_DIR=%ARTIFACT_DIR%\Release"
) else (
    set "GENERATOR=Ninja"
    where ninja.exe >nul 2>&1
    if !errorlevel! neq 0 set "GENERATOR=MinGW Makefiles"

    set "C_COMPILER="
    set "CXX_COMPILER="
    set "EXTRA_FLAGS="

    REM Prefer clang/clang++ targeting MSVC ABI if installed; otherwise fall back to mingw-w64 clang
    where clang.exe >nul 2>&1
    where clang++.exe >nul 2>&1
    if !errorlevel! equ 0 (
        for /f "delims=" %%P in ('where clang.exe') do if not defined C_COMPILER set "C_COMPILER=%%P"
        for /f "delims=" %%P in ('where clang++.exe') do if not defined CXX_COMPILER set "CXX_COMPILER=%%P"
        set "EXTRA_FLAGS=--target=%CLANG_TARGET%"
    ) else (
        where %MINGW_PREFIX%-clang.exe >nul 2>&1
        where %MINGW_PREFIX%-clang++.exe >nul 2>&1
        if !errorlevel! neq 0 (
            echo Error: Neither clang.exe/clang++.exe nor %MINGW_PREFIX%-clang.exe/%MINGW_PREFIX%-clang++.exe found in PATH.
            exit /b 1
        )
        for /f "delims=" %%P in ('where %MINGW_PREFIX%-clang.exe') do if not defined C_COMPILER set "C_COMPILER=%%P"
        for /f "delims=" %%P in ('where %MINGW_PREFIX%-clang++.exe') do if not defined CXX_COMPILER set "CXX_COMPILER=%%P"
    )

    if defined EXTRA_FLAGS (
        cmake -S "%SOURCE_DIR%" -B "%BUILD_DIR%" -G "!GENERATOR!" -DCMAKE_BUILD_TYPE=Release -DTARGET_ARCH=%ARCH_NAME% -DCMAKE_C_COMPILER="!C_COMPILER!" -DCMAKE_CXX_COMPILER="!CXX_COMPILER!" -DCMAKE_C_FLAGS="!EXTRA_FLAGS!" -DCMAKE_CXX_FLAGS="!EXTRA_FLAGS!"
    ) else (
        cmake -S "%SOURCE_DIR%" -B "%BUILD_DIR%" -G "!GENERATOR!" -DCMAKE_SYSTEM_NAME=Windows -DCMAKE_BUILD_TYPE=Release -DTARGET_ARCH=%ARCH_NAME% -DCMAKE_C_COMPILER="!C_COMPILER!" -DCMAKE_CXX_COMPILER="!CXX_COMPILER!"
    )
)

if %errorlevel% neq 0 (
    echo Error: CMake configure failed.
    exit /b %errorlevel%
)

cmake --build "%BUILD_DIR%" --config Release --parallel
if %errorlevel% neq 0 (
    echo Error: CMake build failed.
    exit /b %errorlevel%
)

set "BUILT_DLL="
for /r "%ARTIFACT_DIR%" %%F in (LiteHtmlLib.dll) do (
    if not defined BUILT_DLL set "BUILT_DLL=%%F"
)

if not defined BUILT_DLL (
    echo Error: Built LiteHtmlLib.dll not found under %ARTIFACT_DIR%.
    exit /b 1
)

copy /y "%BUILT_DLL%" "%OUT_DIR%\LiteHtmlLib.dll" >nul
if %errorlevel% neq 0 (
    echo Error: Failed to copy LiteHtmlLib.dll to %OUT_DIR%.
    exit /b %errorlevel%
)

echo.
echo Built: %OUT_DIR%\LiteHtmlLib.dll
dir "%OUT_DIR%\LiteHtmlLib.dll"


set "BUILT_STATIC_LIB="
for /r "%ARTIFACT_DIR%" %%F in (LiteHtmlLib_static.lib) do (
    if not defined BUILT_STATIC_LIB set "BUILT_STATIC_LIB=%%F"
)

if not defined BUILT_STATIC_LIB (
    echo Error: Built LiteHtmlLib_static.lib not found under %ARTIFACT_DIR%.
    exit /b 1
)

copy /y "%BUILT_STATIC_LIB%" "%OUT_DIR%\LiteHtmlLib.lib" >nul
if %errorlevel% neq 0 (
    echo Error: Failed to copy LiteHtmlLib_static.lib to %OUT_DIR%.
    exit /b %errorlevel%
)

echo.
echo Built: %OUT_DIR%\LiteHtmlLib.lib
dir "%OUT_DIR%\LiteHtmlLib.lib"
