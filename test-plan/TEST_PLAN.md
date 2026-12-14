# Test plan: DoodhDiary

| | |
|---|---|
| **Product under test** | DoodhDiary, a delivery and billing tracker (ASP.NET Core API and a JavaScript web page) |
| **Source code** | https://github.com/csekrishnarajm-code/doodhdiary |
| **Live copy** | https://doodhdiary.onrender.com/ |
| **Tester** | Krishnaraj M |
| **Version tested** | the current `main` branch |

## 1. Objective
Check that DoodhDiary bills customers correctly, refuses bad input with clear messages, protects the owner dashboard with the key, and shares a customer's statement only through a link that can be switched off.

## 2. Scope
**In scope**
- Owner login with the key, and the Lock button
- Customers: add, edit, delete, validation
- Products (subscriptions): delivery days, quantity, price, start and end dates
- Calendar: skipped days, extra quantity, back to normal
- Price changes in the middle of a month and the split bill
- Payments, balance brought forward, closing balance and credit
- The public statement link: create, open without a key, stop sharing
- The API: status codes, validation messages and security

**Out of scope**
- Performance and load testing (the live copy runs on a free server that sleeps)
- Testing on many browsers and phones (Chrome on a laptop only)
- Penetration testing

## 3. Test levels and approach
| Level | How | Where |
|---|---|---|
| System, manual | 32 written test cases run by hand in the browser | [TEST_CASES.md](TEST_CASES.md) |
| API, automated | pytest and requests, plus a Postman collection | [../api-tests](../api-tests) |
| UI, automated | Selenium with pytest and page objects | [../ui-tests](../ui-tests) |
| Unit, automated | (the app's own xUnit tests are in its repo; C++ unit testing practice is in [../cpp-unit-tests](../cpp-unit-tests)) | |

**Techniques used:** equivalence partitioning, boundary value analysis (for example a name of 60 and 61 characters, a price of 0 and 0.01, a quantity of 100 and 100.001), positive and negative tests, and checking the status code and the message for every refused request.

## 4. Test environment
- Windows laptop, Chrome (latest)
- Local copy of the app in demo mode (`dotnet run`, key `dev-key`) and the live copy
- Python 3.12, pytest, Selenium, Postman, .NET 10 SDK

## 5. Entry criteria
The app builds and starts, `/api/health` returns `{"status":"ok"}`, and test data can be created.

## 6. Exit criteria
- All high priority test cases are run
- No open defect of Critical or High severity
- All automated tests pass in CI

## 7. Defect handling
Each defect is logged in [../bug-reports/BUG_LOG.md](../bug-reports/BUG_LOG.md) using the [template](../bug-reports/BUG_REPORT_TEMPLATE.md) and follows the life cycle New, Open, Fixed, Retest, Closed (or Reopened, Rejected, Duplicate, Deferred). See [../docs/TESTING_CONCEPTS.md](../docs/TESTING_CONCEPTS.md).

## 8. Risks
| Risk | What I do |
|---|---|
| The free server sleeps, so the first request is slow | Open the live link once before testing and use long waits in automation |
| Tests create data on the live database | Every automated test creates its own customer and deletes it at the end |
| A public practice site (saucedemo.com) changes | The page objects keep locators in one place so a change is easy to fix |

## 9. Deliverables
Test plan, test cases, bug log, API tests, Postman collection, Selenium tests, C++ unit tests and a CI pipeline.
