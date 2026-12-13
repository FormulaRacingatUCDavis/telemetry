cmake_minimum_required(VERSION 3.16)
project(bridge LANGUAGES C)

add_subdirectory(../shared/libs/c dbc)

add_executable(bridge main.c)

target_link_libraries(bridge PRIVATE can_messages)