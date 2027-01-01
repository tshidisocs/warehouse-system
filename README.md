# Warehouse Stock Management System

A Python-based warehouse management system designed to automate
stock tracking, serial-number management and departmental stock
request workflows.

The project replaces a manual Excel-based stock management process
with a database-driven application and a role-based web interface.

## Project Overview

The system manages stock across multiple clients, products and
models while controlling access to operations through departmental
roles.

It is being developed as a practical backend development portfolio
project, with a focus on business logic, database management,
REST APIs, authentication, authorization and automated testing.

## Technology Stack

- Python
- Flask
- SQLite
- SQL
- HTML
- CSS
- JavaScript
- Python unittest
- Git and GitHub

## System Architecture

The application follows a layered architecture to separate HTTP
requests, business rules and database operations.

```text
Frontend (HTML, CSS, JavaScript)
             |
             v
        Flask REST API
           app.py
             |
             v
   Authentication and Services
    auth.py / services.py
             |
             v
       Database Layer
         database.py
             |
             v
       SQLite Database
```

## Features

### Authentication and Authorization

- User registration by administrators.
- Password hashing.
- Token-based authentication.
- Session expiration.
- Login and logout.
- Role-based access control.
- Department and role validation.

### Warehouse Operations

- Receive stock batches.
- Record individual serial numbers.
- Prevent duplicate batch barcodes.
- Prevent duplicate serial numbers.
- Validate clients, products and models.
- Track available and allocated stock.
- Look up individual serial numbers.

### Stock Request Management

- Create stock requests.
- Approve pending requests.
- Allocate available serial numbers.
- Complete approved requests.
- Reject requests when stock is insufficient.
- Record request dates and responsible users.
- Filter requests according to user roles.

### Administration

- View registered users.
- Create new users.
- View stock summaries.
- Access departmental operations.

### Error Handling

- Input validation.
- Custom Python exceptions.
- SQLite integrity constraint handling.
- Appropriate HTTP status codes.
- Transaction rollback when operations fail.

## User Roles

| Role | Department | Responsibility |
|------|------------|----------------|
| ADMIN | ALL | System administration and full access |
| DEPT_X | Warehouse | Receive stock, scan serials and complete requests |
| DEPT_Y | Production | Review and approve stock requests |
| DEPT_W | Finance | Create and track stock requests |

## Stock Request Workflow

```text
Finance creates a request
          |
          v
        PENDING
          |
          v
Production approves the request
          |
          v
       APPROVED
          |
          v
Warehouse checks available stock
          |
          +-------------------+
          |                   |
    Sufficient stock    Insufficient stock
          |                   |
          v                   v
      COMPLETED            REJECTED
```

## Database

The application uses SQLite for persistent data storage.

The database contains five main tables:

| Table | Purpose |
|-------|---------|
| users | User accounts and roles |
| sessions | Authentication tokens and expiration |
| batches | Received stock batches |
| stock_requests | Stock requests and approval records |
| serial_numbers | Individual stock units and their statuses |

Database integrity is maintained using:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Status check constraints.
- Parameterized SQL queries.
- Transactions.

## REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | API health check |
| GET | /warehouse | Warehouse web interface |
| POST | /api/login | Authenticate a user |
| GET | /api/me | Retrieve the current user |
| POST | /api/logout | End a user session |
| GET | /api/stock/summary | Retrieve stock summary |
| POST | /api/batches | Receive a stock batch |
| GET | /api/serials/<serial> | Look up a serial number |
| POST | /api/requests | Create a stock request |
| GET | /api/requests | List stock requests |
| PATCH | /api/requests/<request_id>/approve | Approve a request |
| PATCH | /api/requests/<request_id>/complete | Process an approved request |
| GET | /api/users | List registered users |
| POST | /api/users | Create a user |

Protected API endpoints require an authentication token:

```http
Authorization: Bearer <token>
```

## HTTP Status Codes

| Code | Description |
|------|-------------|
| 200 | Successful operation |
| 201 | Resource created successfully |
| 400 | Invalid input or operation |
| 401 | Missing, invalid or expired authentication |
| 403 | Insufficient permissions |
| 404 | Requested resource not found |

## Project Structure

```text
Warehouse_System/
|
|-- app.py
|-- auth.py
|-- database.py
|-- models.py
|-- services.py
|-- seed_users.py
|
|-- test_app.py
|-- test_auth.py
|-- test_database.py
|-- test_models.py
|-- test_services.py
|
|-- templates/
|   |-- warehouse.html
|
|-- static/
|   |-- css/
|   |   |-- style.css
|   |-- js/
|       |-- warehouse.js
|
|-- .gitignore
|-- README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/tshidisocs/warehouse-system.git
cd warehouse-system
```

### 2. Install Flask

```bash
py -m pip install Flask
```

### 3. Create development test users

```bash
py seed_users.py
```

The SQLite database and required tables are initialized
automatically. Seeded accounts are intended for local testing only.

### 4. Run the application

```bash
py app.py
```

### 5. Open the warehouse interface

Open the following address in your browser:

http://127.0.0.1:5000/warehouse

The API health endpoint is available at:

http://127.0.0.1:5000/

## Testing

The project includes automated tests for:

- Database operations.
- User authentication and authorization.
- Catalog validation.
- Stock management.
- Stock request workflows.
- Insufficient stock handling.
- API endpoints.
- Invalid inputs and restricted operations.

Run the complete test suite:

```bash
py -m unittest discover -v
```

Run the API tests separately:

```bash
py -m unittest test_app -v
```

## Development Roadmap

- [x] Python fundamentals
- [x] Authentication and authorization
- [x] Warehouse business logic
- [x] SQLite database integration
- [x] Flask REST API
- [x] Automated testing
- [x] Frontend integration
- [x] Custom exception handling
- [ ] Dedicated inventory management dashboard
- [ ] Dashboard serial-number search
- [ ] Reporting
- [ ] Production-ready password hashing
- [ ] AWS cloud deployment

## Known Limitations

This application is currently intended for learning and local
development.

Before production deployment, the application requires stronger
password hashing, production-grade configuration, HTTPS, improved
session management, monitoring and additional security testing.

## About the Developer

I completed the IBM Backend Development certificate on Coursera
and developed this project to strengthen my practical backend
development skills.

My current focus is Python, SQL, REST API development, software
testing and cloud computing, with the goal of developing my
knowledge of AWS Solutions Architecture.