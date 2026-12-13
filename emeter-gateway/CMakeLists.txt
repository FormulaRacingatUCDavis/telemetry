cmake_minimum_required(VERSION 3.25)

project(emeter-gateway LANGUAGES C)

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_executable(emeter-gateway main.c)

target_compile_options(emeter-gateway PRIVATE
    -Wall
    -Wextra
    -Wpedantic
)