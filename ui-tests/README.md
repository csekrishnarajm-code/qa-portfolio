# UI tests (Selenium)

- `pages/saucedemo.py` has the page objects: login, products, cart and checkout.
- `test_saucedemo.py` has 17 tests on https://www.saucedemo.com: login rules, sorting, cart badge, checkout and its required fields.
- `test_doodhdiary_ui.py` has 6 tests on my own app. They are skipped unless `DOODH_KEY` is set.
- When a test fails, a screenshot is saved in `screenshots/`.

```bash
pip install -r requirements.txt
pytest -m saucedemo
DOODH_URL=http://127.0.0.1:5080 DOODH_KEY=dev-key pytest -m doodhdiary
```
