# API tests

Two ways to test the DoodhDiary API:

- [pytest](pytest): 79 automated tests with `requests`. Good for CI and for data-driven cases.
- [postman](postman): a collection of 29 requests with 48 assertions that follows one customer from creation to deletion. Good to show in a demo.

Both create their own test data and delete it at the end.

Endpoints covered: health, customers, subscriptions, prices, day changes, calendar, payments, statement, share link and public statement.
