# Testing concepts: my notes

Short notes I keep for revision. Every example comes from the projects in this repo.

## 1. Software Testing Life Cycle (STLC)
1. **Requirement analysis:** read what the software must do and find what can be tested.
2. **Test planning:** decide scope, approach, tools, environment and the exit criteria. See [TEST_PLAN.md](../test-plan/TEST_PLAN.md).
3. **Test case design:** write test cases and prepare test data. See [TEST_CASES.md](../test-plan/TEST_CASES.md).
4. **Test environment setup:** install the app, test data and tools, and check the app starts.
5. **Test execution:** run the tests, compare the actual result with the expected result, log defects.
6. **Test closure:** report what was tested, what passed, what failed, and what risks remain.

## 2. Test scenario and test case
- A **test scenario** is one thing to check, in one line: "Check that a payment reduces the balance."
- A **test case** is the detailed recipe for it: ID, steps, test data, expected result and actual result.
- One scenario usually has several test cases: a normal payment, a payment of 0, a payment with 3 decimals, a payment bigger than the bill.

## 3. Test case design techniques
- **Equivalence partitioning:** split the inputs into groups that should behave the same, and test one value from each group. Payment amount: below 0, exactly 0, a normal amount, above the maximum.
- **Boundary value analysis:** test the edges, because bugs live there. A customer name allows 60 characters, so I test 59, 60 and 61. A price must be more than 0, so I test 0 and 0.01.
- **Positive and negative testing:** a valid input should work (positive) and an invalid input should be refused with a clear message (negative).
- **Error guessing:** use experience, for example empty fields, spaces only, very long text, HTML tags in a name.

## 4. Defect life cycle
```
New -> Assigned -> Open -> Fixed -> Retest -> Verified -> Closed
                      \-> Rejected / Duplicate / Deferred
Retest fails -> Reopened -> Fixed again
```
- **New:** the tester logs the bug.
- **Assigned / Open:** the lead gives it to a developer, who starts work.
- **Fixed:** the developer fixes it and sends it back.
- **Retest / Verified:** the tester repeats the steps and checks the fix, and runs related tests to be sure nothing else broke.
- **Closed:** the fix is confirmed. **Reopened:** the bug still happens.
- **Rejected:** not a bug. **Duplicate:** already logged. **Deferred:** valid, but fixed in a later release.

## 5. Severity and priority
- **Severity** is how bad the effect is on the software. **Priority** is how soon it should be fixed.
- High severity, high priority: the bill total is wrong for every customer.
- High severity, low priority: a crash in a rarely used screen that almost nobody opens.
- Low severity, high priority: the company name is spelled wrong on the home page.
- Low severity, low priority: a small colour difference on a page few people use.

## 6. Types of testing
- **Smoke testing:** a quick check that the main functions work, to decide if the build is worth testing further. For DoodhDiary: open the app, log in, see the list, open a statement.
- **Sanity testing:** a narrow check after a small change or a fix, to confirm that the change works.
- **Regression testing:** run the earlier tests again after a change to be sure old features still work. My automated API and UI tests are my regression suite.
- **Functional testing:** checks what the software does. **Non-functional testing:** checks how well it does it (speed, security, usability).
- **Integration testing:** checks that parts work together, for example the API with the data store. My API tests call the real running app, so they are integration tests.
- **System testing:** checks the whole application end to end. **UAT (acceptance testing):** the customer checks that it meets their need.
- **Exploratory testing:** learning the application and testing at the same time without a written script.

## 7. Test levels and the test pyramid
Many small, fast **unit tests** at the bottom, fewer **integration or API tests** in the middle, and a small number of slow **UI tests** at the top. UI tests are the slowest and the easiest to break, so I automate the important paths only.

## 8. Automation I have done
- **Unit tests:** xUnit for the DoodhDiary billing logic, pytest for JobTrack and ResumeFit, Vitest for React, and doctest for C++ ([cpp-unit-tests](../cpp-unit-tests)).
- **API tests:** pytest with requests and a Postman collection ([api-tests](../api-tests)).
- **UI tests:** Selenium with Python, pytest and the page object pattern ([ui-tests](../ui-tests)).
- **CI:** GitHub Actions runs the tests on every push ([workflow](../.github/workflows/qa.yml)).
- **Level:** Selenium, Azure DevOps and C++ are at a basic level. I understand how they work and can build small examples.

## 9. Good practices I follow
- Each test is independent and cleans up after itself.
- One test checks one thing, and the name says what is expected.
- Use explicit waits in Selenium, never fixed sleeps.
- Keep locators in page objects so a page change is fixed in one place.
- Check the status code and the message, not only that "something came back".
- A bug report must be repeatable: exact steps, expected result, actual result, evidence.

## 10. Common interview questions, with short answers
**Write test cases for a login page.**
Valid user and password logs in; wrong password shows an error; unknown user shows an error; empty username; empty password; both empty; spaces only; very long username; SQL characters in the fields; password is hidden; the Enter key submits; the login button is disabled while the request runs; the account locks after several failures; the session ends after logout and the Back button does not show private pages; the page opens on mobile; the message does not reveal whether the username exists.

**What is the difference between verification and validation?**
Verification asks "are we building the product right?" (reviews, checking against the specification). Validation asks "are we building the right product?" (running the software and checking it meets the user's need).

**What is the difference between a bug, a defect, an error and a failure?**
A person makes an *error* in the code, which creates a *defect* (bug), and when the code runs the software shows a *failure*.

**What is a test plan and what is in it?**
A document with the scope, approach, environment, schedule, risks and entry and exit criteria for the testing.

**What is the difference between smoke and regression testing?**
Smoke is a short check that the build is stable. Regression is the larger re-run of earlier tests to check that a change did not break old features.

**What do you do when a developer says "it works on my machine"?**
Share the exact environment, steps, data and evidence, try to reproduce it on a clean environment, and compare versions and settings.

**How do you decide what to automate?**
Repeated tests that are stable and important (regression, smoke, API checks, data-driven cases). I do not automate one-time tests or screens that change every week.

**What is root cause analysis?**
Finding why the defect happened, not only where it shows. In BugHunt I wrote bugs on purpose and checked each one by running the broken and the fixed code, so I know exactly which line causes the wrong result.
