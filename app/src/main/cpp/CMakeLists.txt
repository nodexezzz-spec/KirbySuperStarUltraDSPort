cmake_minimum_required(VERSION 3.22.1)
project(kirby_native_engine LANGUAGES CXX)

add_library(kirby_engine SHARED native_engine.cpp)
target_compile_features(kirby_engine PRIVATE cxx_std_20)
target_compile_options(kirby_engine PRIVATE -Wall -Wextra -Werror)
find_library(log-lib log)
target_link_libraries(kirby_engine PRIVATE ${log-lib})
