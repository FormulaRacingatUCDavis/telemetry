add_library(can_messages STATIC
    cm200_db.c
    fe13_db.c
)

target_include_directories(can_messages PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}
)