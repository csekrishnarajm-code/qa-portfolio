# QA Portfolio

This repo is my software testing practice. I tested my own web app, **DoodhDiary** ([code](https://github.com/csekrishnarajm-code/doodhdiary), [live demo](https://doodhdiary.onrender.com/)), in four ways: by hand with written test cases, through its API, through the browser with Selenium, and I also practised unit testing in C++.

I am a fresher with a development background, so I wanted to show that I can also design test cases, find and report defects, and automate regression tests.

## What is inside

| Folder | What it has | Size |
|---|---|---|
| [test-plan](test-plan) | A test plan and manual test cases (also as CSV for Excel) | 32 test cases |
| [bug-reports](bug-reports) | A bug report template and a bug log | see the log |
| [api-tests/pytest](api-tests/pytest) | API tests with pytest and requests | 79 tests |
| [api-tests/postman](api-tests/postman) | A Postman collection with test scripts, runnable with Newman | 29 requests, 48 assertions |
| [ui-tests](ui-tests) | Selenium tests in Python with the page object pattern | 17 tests on saucedemo.com, 6 on DoodhDiary |
| [cpp-unit-tests](cpp-unit-tests) | Unit tests for a small C++ class hierarchy, with doctest | 22 tests |
| [docs](docs) | My notes: STLC, defect life cycle, severity and priority, test techniques, interview answers | |
| [.github/workflows](.github/workflows/qa.yml) | GitHub Actions runs the C++, API and UI tests on every push | |

## How I tested

- **Test design:** equivalence partitioning, boundary value analysis, positive and negative cases. For example a customer name of 60 and 61 characters, a price of 0 and 0.01, a quantity of 100 and 100.001, and a bill line of 0.125 that must round to 0.13.
- **API tests:** each test creates its own customer and deletes it afterwards, so tests do not depend on each other. They check the status code, the response body and the error message. They cover the owner key, validation, billing across a price change, skipped and extra days, payments and the share link.
- **UI tests:** Selenium with explicit waits, page objects, and a screenshot saved when a test fails. The shop tests run on [saucedemo.com](https://www.saucedemo.com), a practice site made for testers. The DoodhDiary UI tests run against any copy of my app.
- **Unit tests:** doctest for C++. I broke the code on purpose (for example `>` changed to `>=` in a withdrawal) to check that the tests fail when they should.

## Run it yourself

**API tests** (start the app first, see its README; demo mode uses the key `dev-key`):
```bash
cd api-tests/pytest
pip install -r requirements.txt
pytest                                   # default: http://127.0.0.1:5080 with key dev-key
BASE_URL=https://your-app API_KEY=your-key pytest      # another copy
```

**Postman:** import `api-tests/postman/DoodhDiary.postman_collection.json` and one of the environment files, then run the collection. Or from a terminal:
```bash
npx newman run api-tests/postman/DoodhDiary.postman_collection.json -e api-tests/postman/DoodhDiary.local.postman_environment.json
```

**Selenium tests** (need Google Chrome; Selenium downloads the matching driver by itself):
```bash
cd ui-tests
pip install -r requirements.txt
pytest -m saucedemo                      # the practice shop
DOODH_URL=http://127.0.0.1:5080 DOODH_KEY=dev-key pytest -m doodhdiary
HEADLESS=1 pytest -m saucedemo           # without a browser window
```

**C++ unit tests:**
```bash
cd cpp-unit-tests
cmake -S . -B build && cmake --build build && ./build/bank_tests
```

## Defects
Every defect is logged in [bug-reports/BUG_LOG.md](bug-reports/BUG_LOG.md) with steps, expected and actual result, severity and priority.

## Honest notes
- Selenium, Azure DevOps and C++ are at a basic level for me. These tests show what I can build, and I am learning more.
- The DoodhDiary live copy runs on a free server that sleeps, so the first request can take up to a minute.
- Automated tests create and delete their own test data. Please do not run them against a database that holds real customers.

## About me
Krishnaraj M, fresher software engineer from Hosur, Tamil Nadu.
[LinkedIn](https://www.linkedin.com/in/krishnaraj-m-2a4585371/) | [GitHub](https://github.com/csekrishnarajm-code) | csekrishnarajm@gmail.com
