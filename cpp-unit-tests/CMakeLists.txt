cmake_minimum_required(VERSION 3.16)
project(bank_account_tests CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(bank src/bank_account.cpp)
target_include_directories(bank PUBLIC include)
target_compile_options(bank PRIVATE -Wall -Wextra -Wpedantic)

add_executable(bank_tests tests/test_bank_account.cpp)
target_include_directories(bank_tests PRIVATE third_party)
target_link_libraries(bank_tests PRIVATE bank)

enable_testing()
add_test(NAME bank_tests COMMAND bank_tests)
