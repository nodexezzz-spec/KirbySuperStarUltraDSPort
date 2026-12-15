cmake_minimum_required(VERSION 3.22.1)
project(kirby_native_engine LANGUAGES C CXX)

if(NOT DEFINED NDSRECOMP_ROOT OR NOT EXISTS "${NDSRECOMP_ROOT}/runner/CMakeLists.txt")
    message(FATAL_ERROR "NDSRECOMP_ROOT must point to the pinned ndsrecomp checkout")
endif()
if(NOT DEFINED NDS_RECOMP_UI_ROOT OR NOT EXISTS "${NDS_RECOMP_UI_ROOT}/src/common/recomp_runtime_ui.c")
    message(FATAL_ERROR "NDS_RECOMP_UI_ROOT must point to the pinned recomp-ui checkout")
endif()

# The preparation script converts upstream's desktop executable target into
# a static runtime archive and removes its command-line main(). Keep the
# desktop frontend headless; Android presentation is provided by the app.
set(NDS_RECOMP_UI_ROOT "${NDS_RECOMP_UI_ROOT}" CACHE PATH "" FORCE)
set(NDS_SDL_BACKEND "NONE" CACHE STRING "" FORCE)
set(NDS_ENABLE_COMPUTE_RENDERER OFF CACHE BOOL "" FORCE)
set(NDS_BOOTSTRAP_FIRMWARE ON CACHE BOOL "" FORCE)
set(NDS_ENABLE_PCAP_BACKEND OFF CACHE BOOL "" FORCE)
add_subdirectory("${NDSRECOMP_ROOT}/runner" "${CMAKE_BINARY_DIR}/ndsrecomp" EXCLUDE_FROM_ALL)

add_library(kirby_engine SHARED
    native_engine.cpp
    nds_runtime_bridge.cpp)
target_compile_features(kirby_engine PRIVATE cxx_std_20)
target_compile_options(kirby_engine PRIVATE -Wall -Wextra -Werror)
target_include_directories(kirby_engine PRIVATE
    "${NDSRECOMP_ROOT}/runner/src"
    "${NDSRECOMP_ROOT}/recompiler/armv4t")
find_library(log-lib log)
target_link_libraries(kirby_engine PRIVATE nds_runner ${log-lib})
