cmake_minimum_required(VERSION 3.15)
project(LiteHtmlLib LANGUAGES C CXX)

# Compatibility entry point. The supported build entry point is LiteHtmlLib/CMakeLists.txt.
add_subdirectory(
    "${CMAKE_CURRENT_LIST_DIR}/.."
    "${CMAKE_CURRENT_BINARY_DIR}/LiteHtmlLib"
)
