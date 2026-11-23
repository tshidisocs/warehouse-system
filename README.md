# Warehouse Stock Automation System

A Python backend that replaces an Excel-based process for tracking device stock across
three clients, with approval workflows between three departments.

**Status: work in progress.** I'm building it in small, tested pieces as I learn.

## The problem

A warehouse tracked new stock in Excel. Excel can't control who does what, doesn't
enforce the approval order, and can't stop stock being allocated twice.

## How it works

1. **Warehouse (Dept X)** receives a batch of stock and scans each unit's serial number.
   The system generates a batch barcode.
2. **Finance (Dept W)** creates a stock request: client, product, model, quantity.
3. **Production (Dept Y)** approves the request.
4. **Warehouse (Dept X)** checks stock. If there's enough, the units are allocated and the
   request is completed. If not, the request is rejected with the reason.

## What's built so far

- Authentication: hashed passwords, sessions with expiry, logout
- Authorization: role checks, and a rule that each role belongs to its own department
- Stock rules: catalog validation, available-stock counts, all-or-nothing allocation
- Request workflow: PENDING, APPROVED, COMPLETED or REJECTED, enforced in order
- Batch receiving with duplicate and empty-scan checks
- A browser demo of the login flow in `static/`

## Design decisions

- **Layers:** `auth.py`, `services.py` and `models.py` are separate, so the rules don't
  depend on the web framework or the database.
- **All-or-nothing:** a rejected request or a refused batch changes nothing.
- **Enums for statuses,** so a typo is an error and not a silent bug.
- **Records link by id,** not by name.

## Project structure

```
Warehouse_System/
├── auth.py             Users, hashed passwords, login, sessions, logout, role checks
├── models.py           Status enums and the client/product/model catalog
├── services.py         Warehouse rules: validation, stock counts, allocation,
│                       requests, batch receiving, barcodes
├── test_auth.py        Checks for the authentication and role logic
├── test_models.py      Checks for the enums and the catalog
├── test_services.py    Checks for the stock and request rules
├── static/
│   └── warehouse_frontend_demo.html   Browser demo of the login flow
├── .gitignore
└── README.md
```

## Running the tests

Requires Python 3. There are no packages to install.

```
python test_auth.py
python test_models.py
python test_services.py
```

The tests are scripts that print their results. Each one is checked against the output I
expect. Automated assertions are on the roadmap.

## Roadmap

- [x] Authentication and roles
- [x] Stock and request rules
- [ ] Scan a batch barcode
- [ ] SQLite storage
- [ ] Flask API
- [ ] Connect the browser demo to the API
- [ ] Automated tests
- [ ] Deploy on AWS

## Known limitations

- Data is held in Python lists, so it's lost when the program ends (SQLite is next).
- Passwords use SHA-256 to learn the idea. A production system should use bcrypt or Argon2 with a salt.

## About me
I completed the IBM Backend Development certificate on Coursera and I'm now building this project to practice writing and testing backend code. I'm working towards an AWS
certification and plan to deploy it there.

[Completed:- IBM Backend Development certificate. Currently building this and studying for AWS]
