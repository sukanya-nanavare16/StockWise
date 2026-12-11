# StockWise – Smart Inventory & Expiry Management System

StockWise is a web-based inventory management system developed using Python and Django. It helps small businesses manage their products, monitor stock levels, track expiry dates, and generate inventory reports.

## Features

- User Registration and Login
- Dashboard with Inventory Statistics
- Add, Edit, and Delete Products
- Stock In and Stock Out Management
- Stock Transaction History
- Low Stock Alerts
- Product Expiry Tracking
- Product Search and Category Filtering
- Interactive Dashboard Charts
- PDF and CSV Report Generation

## Technologies Used

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **Charts:** Chart.js
- **PDF Reports:** ReportLab
- **Version Control:** Git and GitHub

## Project Structure

```text
StockWise/
│
├── config/
├── inventory/
│   ├── migrations/
│   └── templates/
├── manage.py
├── run.bat
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/sukanya-nanavare16/StockWise.git
```

2. Open the project folder:

```bash
cd StockWise
```

3. Install the required packages:

```bash
py -m pip install django python-dotenv reportlab
```

4. Create a `.env` file in the project root and add:

```text
DJANGO_SECRET_KEY=your-secret-key
```

Generate a new secret key for your own local setup. Do not share or commit your `.env` file.

5. Apply database migrations:

```bash
py manage.py migrate
```

6. Create an administrator account (optional):

```bash
py manage.py createsuperuser
```

7. Start the development server:

```bash
py manage.py runserver
```

8. Open your browser:

```text
http://127.0.0.1:8000/
```

## Project Purpose

StockWise aims to simplify inventory management, reduce manual errors, prevent stock shortages, and help users monitor product expiry dates efficiently.

Author

Sukanya Nanavare

B.Sc. Computer Science

Final Year Academic Project


## Application Screenshots

### Login Page
![Login Page](screenshots/login.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Product Management
![Product Management](screenshots/products.png)

### Expiry Alerts
![Expiry Alerts](screenshots/expiry-alerts.png)

### Inventory Reports
![Inventory Reports](screenshots/report1.1.png)
![Inventory Reports](screenshots/report1.2.png)