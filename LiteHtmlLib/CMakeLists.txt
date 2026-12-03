cmake_minimum_required(VERSION 3.15)

project(LiteHtmlLib LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

set(LITEHTML_LIB_DIR "${CMAKE_CURRENT_LIST_DIR}")
set(LITEHTML_ROOT_DIR "${LITEHTML_LIB_DIR}/..")
set(LITEHTML_ENGINE_DIR "${LITEHTML_ROOT_DIR}/litehtml")

set(LITEHTML_TARGET_ARCH "" CACHE STRING "Target architecture (x86, x64, or arm64)")
if(NOT LITEHTML_TARGET_ARCH)
    string(TOLOWER "${CMAKE_SYSTEM_PROCESSOR}" SYSTEM_PROCESSOR_LOWER)
    if(SYSTEM_PROCESSOR_LOWER MATCHES "^(x86_64|amd64)$")
        set(LITEHTML_TARGET_ARCH "x64")
    elseif(SYSTEM_PROCESSOR_LOWER MATCHES "^(aarch64|arm64)$")
        set(LITEHTML_TARGET_ARCH "arm64")
    elseif(SYSTEM_PROCESSOR_LOWER MATCHES "^(x86|i[3-6]86)$")
        set(LITEHTML_TARGET_ARCH "x86")
    else()
        message(FATAL_ERROR "Unsupported target processor: ${CMAKE_SYSTEM_PROCESSOR}")
    endif()
endif()

set(SOURCE_LITEHTMLLIB
    "${LITEHTML_LIB_DIR}/src/dllmain.cpp"
    "${LITEHTML_LIB_DIR}/src/DocContainer.cpp"
    "${LITEHTML_LIB_DIR}/src/Globals.cpp"
    "${LITEHTML_LIB_DIR}/src/TagElement.cpp"
)

set(SOURCE_LITEHTML
    "${LITEHTML_ENGINE_DIR}/src/background.cpp"
    "${LITEHTML_ENGINE_DIR}/src/box.cpp"
    "${LITEHTML_ENGINE_DIR}/src/context.cpp"
    "${LITEHTML_ENGINE_DIR}/src/css_length.cpp"
    "${LITEHTML_ENGINE_DIR}/src/css_selector.cpp"
    "${LITEHTML_ENGINE_DIR}/src/document.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_anchor.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_base.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_before_after.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_body.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_break.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_cdata.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_comment.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_div.cpp"
    "${LITEHTML_ENGINE_DIR}/src/element.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_font.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_image.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_link.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_para.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_script.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_space.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_style.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_table.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_td.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_text.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_title.cpp"
    "${LITEHTML_ENGINE_DIR}/src/el_tr.cpp"
    "${LITEHTML_ENGINE_DIR}/src/html.cpp"
    "${LITEHTML_ENGINE_DIR}/src/html_tag.cpp"
    "${LITEHTML_ENGINE_DIR}/src/iterators.cpp"
    "${LITEHTML_ENGINE_DIR}/src/media_query.cpp"
    "${LITEHTML_ENGINE_DIR}/src/style.cpp"
    "${LITEHTML_ENGINE_DIR}/src/stylesheet.cpp"
    "${LITEHTML_ENGINE_DIR}/src/table.cpp"
    "${LITEHTML_ENGINE_DIR}/src/utf8_strings.cpp"
    "${LITEHTML_ENGINE_DIR}/src/web_color.cpp"
)

set(SOURCE_GUMBO
    "${LITEHTML_ENGINE_DIR}/src/gumbo/attribute.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/char_ref.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/error.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/parser.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/string_buffer.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/string_piece.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/tag.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/tokenizer.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/utf8.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/util.c"
    "${LITEHTML_ENGINE_DIR}/src/gumbo/vector.c"
)

set(ALL_SOURCES
    ${SOURCE_LITEHTMLLIB}
    ${SOURCE_LITEHTML}
    ${SOURCE_GUMBO}
)

set(LITEHTML_INCLUDE_DIRS
    "${LITEHTML_LIB_DIR}/src"
    "${LITEHTML_ENGINE_DIR}/src"
    "${LITEHTML_ENGINE_DIR}/include"
)

if(WIN32)
    if(NOT LITEHTML_TARGET_ARCH MATCHES "^(x86|x64|arm64)$")
        message(FATAL_ERROR "Unsupported Windows architecture: ${LITEHTML_TARGET_ARCH}")
    endif()
    message(STATUS "Building LiteHtmlLib for Windows ${LITEHTML_TARGET_ARCH}")
    set(SHARED_TARGET LiteHtmlLib)
    set(STATIC_TARGET LiteHtmlLibStatic)

    if(MSVC OR (CMAKE_CXX_COMPILER_ID MATCHES "Clang" AND CMAKE_CXX_SIMULATE_ID MATCHES "MSVC"))
        set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
    endif()
elseif(CMAKE_SYSTEM_NAME STREQUAL "Linux")
    if(NOT LITEHTML_TARGET_ARCH MATCHES "^(x64|arm64)$")
        message(FATAL_ERROR "Unsupported Linux architecture: ${LITEHTML_TARGET_ARCH}")
    endif()
    message(STATUS "Building LiteHtmlLib for Linux ${LITEHTML_TARGET_ARCH}")
    set(SHARED_TARGET litehtml)
    set(STATIC_TARGET litehtml_static)
else()
    message(FATAL_ERROR "Unsupported target operating system: ${CMAKE_SYSTEM_NAME}")
endif()

set(CMAKE_POSITION_INDEPENDENT_CODE ON)

add_library(${SHARED_TARGET} SHARED ${ALL_SOURCES})
add_library(${STATIC_TARGET} STATIC ${ALL_SOURCES})

foreach(target IN ITEMS ${SHARED_TARGET} ${STATIC_TARGET})
    target_include_directories(${target} PRIVATE ${LITEHTML_INCLUDE_DIRS})
	
	if(WIN32)
		if(NOT MINGW)
			target_include_directories(${target} PRIVATE "${LITEHTML_LIB_DIR}/compat")
		endif()
	
		target_compile_definitions(${target} PRIVATE 
			_WIN32 
			WIN32
			LITEHTML_UTF8
		)
	endif()
endforeach()

target_compile_definitions(${STATIC_TARGET} PRIVATE LITEHTML_STATIC)

set_target_properties(${SHARED_TARGET} PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES
)

set_target_properties(${STATIC_TARGET} PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES
)

if(WIN32)
    set_target_properties(${SHARED_TARGET} PROPERTIES
        OUTPUT_NAME "litehtml"
        PREFIX ""
        SUFFIX ".dll"
    )
    set_target_properties(${STATIC_TARGET} PROPERTIES
        OUTPUT_NAME "litehtml_static"
        PREFIX ""
        SUFFIX ".lib"
    )

    if(MSVC)
        foreach(target IN ITEMS ${SHARED_TARGET} ${STATIC_TARGET})
            target_compile_options(${target} PRIVATE /utf-8 /O2)
        endforeach()
    else()
        foreach(target IN ITEMS ${SHARED_TARGET} ${STATIC_TARGET})
            target_compile_options(${target} PRIVATE
                $<$<COMPILE_LANGUAGE:CXX>:-O3>
                $<$<COMPILE_LANGUAGE:C>:-O3>
            )
        endforeach()
    endif()

    if(MINGW)
        foreach(target IN ITEMS ${SHARED_TARGET} ${STATIC_TARGET})
            target_link_options(${target} PRIVATE -static-libgcc -static-libstdc++)
        endforeach()
    endif()
else()
    set_target_properties(${SHARED_TARGET} PROPERTIES
        OUTPUT_NAME "litehtml"
        PREFIX "lib"
        SUFFIX ".so"
    )
    set_target_properties(${STATIC_TARGET} PROPERTIES
        OUTPUT_NAME "litehtml"
        PREFIX "lib"
        SUFFIX ".a"
    )

	foreach(target IN ITEMS ${SHARED_TARGET} ${STATIC_TARGET})
        target_compile_options(${target} PRIVATE
			"$<$<COMPILE_LANGUAGE:CXX>:-O3;-fPIC>"
			"$<$<COMPILE_LANGUAGE:CXX>:-include>"
			"$<$<COMPILE_LANGUAGE:CXX>:cstdint>"
			"$<$<COMPILE_LANGUAGE:C>:-O3;-fPIC>"
        )
    endforeach()
	
	target_link_libraries(${SHARED_TARGET} PRIVATE m)
endif()

if(WIN32)
    set(NATIVE_RUNTIME_DIR "${LITEHTML_ROOT_DIR}/runtimes/win-${LITEHTML_TARGET_ARCH}/native")

	# don't need the .lib from shared as it's only used via p/invoke
    install(TARGETS ${SHARED_TARGET}
        RUNTIME DESTINATION "${NATIVE_RUNTIME_DIR}"
    )
    install(TARGETS ${STATIC_TARGET}
        ARCHIVE DESTINATION "${NATIVE_RUNTIME_DIR}"
    )
else()
    set(NATIVE_RUNTIME_DIR "${LITEHTML_ROOT_DIR}/runtimes/linux-${LITEHTML_TARGET_ARCH}/native")

    install(TARGETS ${SHARED_TARGET}
        LIBRARY DESTINATION "${NATIVE_RUNTIME_DIR}"
    )
    install(TARGETS ${STATIC_TARGET}
        ARCHIVE DESTINATION "${NATIVE_RUNTIME_DIR}"
    )
endif()
