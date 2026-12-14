# C++ unit tests

A small class hierarchy (`BankAccount` and `SavingsAccount`) with 22 unit tests, written to practise unit testing in C++ with
classes, inheritance, virtual functions and exceptions. Tests use [doctest](https://github.com/doctest/doctest) (one header file, included in `third_party`).

What the tests cover: creating accounts, deposits, withdrawals, exceptions, boundary values (balance exactly zero, a withdrawal of the whole balance, one paisa over the balance, interest rate 0 and 100), polymorphism through a base class pointer and copying.

## Run
```bash
cmake -S . -B build
cmake --build build
./build/bank_tests          # or: ctest --test-dir build --output-on-failure
```
On Windows with Visual Studio's tools: `cmake -S . -B build` then `cmake --build build --config Debug` then `build\Debug\bank_tests.exe`.
