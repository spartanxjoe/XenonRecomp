# cmake_minimum_required (VERSION 3.16)

project("XenonAnalyse")

add_executable(XenonAnalyse 
    "main.cpp" 
    "function.cpp")

target_link_libraries(XenonAnalyse PRIVATE XenonUtils fmt::fmt)

add_library(LibXenonAnalyse "function.cpp")
target_include_directories(LibXenonAnalyse PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_link_libraries(LibXenonAnalyse PUBLIC XenonUtils)

option(XENONANALYSE_TESTS "Build XenonAnalyse unit tests" OFF)
if (XENONANALYSE_TESTS)
    enable_testing()
    add_executable(xenonanalyse_switch_walker_test
        "tests/switch_aware_walker_test.cpp")
    target_link_libraries(xenonanalyse_switch_walker_test PRIVATE LibXenonAnalyse)
    add_test(NAME switch_walker COMMAND xenonanalyse_switch_walker_test)
endif()

