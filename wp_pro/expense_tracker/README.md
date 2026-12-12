# SpendSmart – Personal Expense Tracker
**Web Programming Lab (DS_3263) – Course Project**

---

## Project Overview
SpendSmart is a full-stack personal expense tracker built with Django, MySQL, and a responsive Bootstrap 5 frontend. Users can register, log in, and manage their daily expenses with real-time charts and AJAX-powered CRUD operations — no page reloads.

---

## Technologies Used
| Layer | Technology |
|---|---|
| Frontend markup | HTML5 |
| Styling | CSS3, Bootstrap 5 |
| Client scripting | JavaScript (ES6), jQuery 3.7 |
| Async requests | AJAX (jQuery `$.ajax`) |
| Charts | Chart.js 4 |
| Backend framework | Python 3, Django 4.2 |
| REST API | Django JSON views (RESTful) |
| Database | MySQL 8 via Django ORM |

---

## Features
- User registration and login (Django auth)
- Add / Edit / Delete expenses (AJAX, no page reload)
- Category tagging with colour-coded badges
- Live search + filter by category and month
- Monthly trend bar chart
- Per-category doughnut chart for current month
- Responsive dark-themed UI

---

## Project Structure
```
expense_tracker/
├── expense_tracker/        # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── expenses/               # Main Django app
│   ├── models.py           # Category, Expense models
│   ├── views.py            # Page views + REST API
│   ├── urls.py             # URL routing
│   ├── admin.py
│   ├── fixtures/
│   │   └── categories.json # Seed data
│   └── templates/expenses/
│       ├── base.html
│       ├── dashboard.html  # Main page (AJAX + charts)
│       ├── login.html
│       └── register.html
├── schema.sql              # MySQL schema reference
├── requirements.txt
└── manage.py
```

---

## Setup Instructions

### 1. Prerequisites
- Python 3.10+
- MySQL 8.0+
- pip

### 2. Create MySQL database
```sql
CREATE DATABASE expense_tracker_db CHARACTER SET utf8mb4;
CREATE USER 'expense_user'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON expense_tracker_db.* TO 'expense_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. Configure database credentials
Edit `expense_tracker/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'expense_tracker_db',
        'USER': 'expense_user',
        'PASSWORD': 'yourpassword',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Load category seed data
```bash
python manage.py loaddata expenses/fixtures/categories.json
```

### 7. Create superuser (optional)
```bash
python manage.py createsuperuser
```

### 8. Start server
```bash
python manage.py runserver
```

### 9. Open browser
```
http://127.0.0.1:8000/
```

---

## REST API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/expenses/` | List all (supports `?search=`, `?category=`, `?month=YYYY-MM`) |
| POST | `/api/expenses/` | Create expense |
| GET | `/api/expenses/<id>/` | Get single expense |
| PUT | `/api/expenses/<id>/` | Update expense |
| DELETE | `/api/expenses/<id>/` | Delete expense |
| GET | `/api/summary/` | Monthly totals + category breakdown |
| GET | `/api/categories/` | List all categories |

### Example: Create expense
```
POST /api/expenses/
Content-Type: application/json
X-CSRFToken: <token>

{
  "title": "Grocery shopping",
  "amount": 850.00,
  "category_id": 1,
  "date": "2025-04-15",
  "description": "Weekly groceries"
}
```

---

## How AJAX Is Used
All CRUD operations and filtering use `$.ajax()` against the REST endpoints — the page never fully reloads. Live search debounces input and calls `GET /api/expenses/?search=...` automatically.

---

## Evaluation Checklist
- HTML – structured templates with base layout
- CSS – custom dark theme with CSS variables
- Bootstrap 5 – responsive grid, modals, tables, forms
- JavaScript – DOM manipulation, event handling
- jQuery – AJAX calls, live DOM updates
- AJAX – add/edit/delete/search without page reload
- Django – views, ORM, auth, URL routing, templates
- MySQL – relational DB with foreign keys and indexes
- RESTful API – 7 endpoints covering GET/POST/PUT/DELETE
- Full CRUD on expenses with validation
