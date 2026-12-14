# Test cases: DoodhDiary

32 manual test cases for the DoodhDiary web app. Fill in **Actual result** and **Status** (Pass, Fail, Blocked) when you run them, and log every failure in [../bug-reports/BUG_LOG.md](../bug-reports/BUG_LOG.md).

The same table is in [test_cases.csv](test_cases.csv) so it can be opened in Excel.

Types: **Positive** (normal use), **Negative** (wrong input should be refused), **Boundary** (values at the edge of what is allowed).

| Test ID | Module | Scenario | Steps | Test data | Expected result | Priority | Type | Actual result | Status |
|---|---|---|---|---|---|---|---|---|---|
| TC-001 | Login | Valid owner key opens the dashboard | 1. Open the app. 2. Type the owner key. 3. Click Open. | Valid owner key | Customer list and the Add customer button are shown. The Lock button is visible. | High | Positive |  | Not run |
| TC-002 | Login | Wrong owner key is rejected | 1. Open the app. 2. Type a wrong key. 3. Click Open. | Key: wrong-key-123 | Message 'That key is not correct.' is shown. The dashboard stays hidden. | High | Negative |  | Not run |
| TC-003 | Login | Empty key cannot be submitted | 1. Open the app. 2. Leave the key empty. 3. Click Open. | Empty key | The browser asks to fill in the field. The dashboard stays hidden. | Medium | Negative |  | Not run |
| TC-004 | Login | Lock returns to the login form | 1. Log in. 2. Click Lock. 3. Refresh the page. | Valid owner key | The login form is shown after Lock and still shown after the refresh. | Medium | Positive |  | Not run |
| TC-005 | Security | The API refuses a request without the key | 1. In a new tab open the address of /api/customers. | No key header | The response says 'Missing or wrong API key.' (status 401). No customer data is shown. | High | Negative |  | Not run |
| TC-006 | Customers | Add a customer with a name only | 1. Click Add customer. 2. Type a name. 3. Click Save. | Name: Sharma Family | The customer appears in the list, is selected, and shows 'No contact details'. | High | Positive |  | Not run |
| TC-007 | Customers | Add a customer with all fields | 1. Click Add customer. 2. Fill name, phone and address. 3. Save. | Phone: 98765 43210 | The phone and address are shown under the customer name. | Medium | Positive |  | Not run |
| TC-008 | Customers | A name of exactly 60 characters is accepted | 1. Add a customer with a 60-character name. 2. Save. | 60 letters A | The customer is saved. | Medium | Boundary |  | Not run |
| TC-009 | Customers | The name field stops at 60 characters | 1. Click Add customer. 2. Type 61 characters in the name field. | 61 letters A | Only 60 characters stay in the field. | Medium | Boundary |  | Not run |
| TC-010 | Customers | A phone number with letters is rejected | 1. Add a customer. 2. Type letters in the phone field. 3. Save. | Phone: abc | An error about the phone is shown and the dialog stays open. | Medium | Negative |  | Not run |
| TC-011 | Customers | HTML in a name is shown as plain text | 1. Add a customer whose name contains HTML tags. 2. Look at the list and the heading. | Name: <b>Test</b> | The tags are shown as text. Nothing becomes bold. | High | Negative |  | Not run |
| TC-012 | Customers | Edit a customer | 1. Select a customer. 2. Click Edit. 3. Change the name. 4. Save. | New name | The new name shows in the list and in the heading. | Medium | Positive |  | Not run |
| TC-013 | Customers | Delete a customer | 1. Select a customer. 2. Click Delete. 3. Confirm. | Any test customer | The customer disappears from the list together with its products. | Medium | Positive |  | Not run |
| TC-014 | Products | Add a milk subscription | 1. Click Add product. 2. Fill Milk, litre, 1.5, price 58, all days. 3. Save. | Start: first day of this month | A Milk card with a calendar is shown: '1.5 litre on every day' and the price. | High | Positive |  | Not run |
| TC-015 | Products | A product needs at least one delivery day | 1. Click Add product. 2. Untick all seven days. 3. Save. | No days | The message 'Choose at least one delivery day.' is shown. | High | Negative |  | Not run |
| TC-016 | Products | A price of 0 is rejected | 1. Click Add product. 2. Type a price of 0. 3. Save. | Price: 0 | The price is not accepted (field limit or a message that the price must be more than 0). | High | Boundary |  | Not run |
| TC-017 | Products | A price with 3 decimals is rejected | 1. Click Add product. 2. Type a price with 3 decimals. 3. Save. | Price: 58.123 | The price is not accepted. | Medium | Negative |  | Not run |
| TC-018 | Products | An end date before the start date is rejected | 1. Click Add product. 2. Set the end date before the start date. 3. Save. | End before start | The message 'The end date cannot be before the start date.' is shown. | Medium | Negative |  | Not run |
| TC-019 | Products | A quantity above 100 is rejected | 1. Click Add product. 2. Type a quantity above 100. 3. Save. | Quantity: 101 | The quantity is not accepted. 100 is accepted. | Medium | Boundary |  | Not run |
| TC-020 | Calendar | Skipping a day reduces the bill | 1. Click a delivery day. 2. Click Skip this day. | Any day this month | The day shows 'skip', the product line shows '1 skipped', and the total drops by one day. | High | Positive |  | Not run |
| TC-021 | Calendar | An extra quantity on a day increases the bill | 1. Click a day. 2. Type a bigger quantity. 3. Save. | Quantity: 3 | The day is highlighted and the total goes up by the extra litres. | High | Positive |  | Not run |
| TC-022 | Calendar | Back to normal restores the day | 1. Open a skipped day. 2. Click Back to normal. | A skipped day | The day shows the normal quantity again and the bill returns to the earlier total. | Medium | Positive |  | Not run |
| TC-023 | Billing | A price change in the middle of the month splits the bill | 1. Click New price. 2. Set a new price from the 16th. 3. Save. | New price from day 16 | Two lines for the product, with the old price up to the 15th and the new price from the 16th. | High | Positive |  | Not run |
| TC-024 | Billing | Each line is rounded once, halves up | 1. Add a product with quantity 0.5 and price 0.25 that starts and ends on the same day. | 0.5 x 0.25 = 0.125 | The line amount is 0.13. | Medium | Boundary |  | Not run |
| TC-025 | Billing | An unpaid bill is carried into the next month | 1. Leave this month unpaid. 2. Change the month to the next one. | Next month | 'Balance brought forward' equals the previous month's closing balance. | High | Positive |  | Not run |
| TC-026 | Payments | Record a payment | 1. Click Record payment. 2. Type an amount. 3. Save. | Amount: 500, note: UPI | A payment row appears and the closing balance goes down by 500. | High | Positive |  | Not run |
| TC-027 | Payments | A payment of 0 is rejected | 1. Click Record payment. 2. Type 0. 3. Save. | Amount: 0 | The message 'Amount must be more than 0.' is shown. | Medium | Boundary |  | Not run |
| TC-028 | Payments | A payment with 3 decimals is rejected | 1. Click Record payment. 2. Type an amount with 3 decimals. 3. Save. | Amount: 12.345 | An error about the number of decimal places is shown. | Medium | Negative |  | Not run |
| TC-029 | Payments | Paying more than the bill shows a credit | 1. Record a payment bigger than the bill. | Amount above the bill | The closing line says 'Credit (paid in advance)' with the extra amount. | Medium | Positive |  | Not run |
| TC-030 | Share link | The share link shows the statement without a key | 1. Click Share statement. 2. Copy the link. 3. Open it in a private window. | Share link | The customer's statement is shown with no edit buttons and no key was asked. | High | Positive |  | Not run |
| TC-031 | Share link | Stopping sharing disables the link | 1. Click Stop sharing. 2. Open the old link again. | Old share link | The page says 'This link is no longer active. Ask for a new one.' | High | Negative |  | Not run |
| TC-032 | Share link | A wrong token shows the same message | 1. Open s.html with a random 32-character token. | Token: 00000000000000000000000000000000 | The page says 'This link is no longer active. Ask for a new one.' | Medium | Negative |  | Not run |
