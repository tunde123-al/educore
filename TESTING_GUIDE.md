# EduCore Testing & Setup Guide

## Quick Start

### Prerequisites
- Python 3.13+
- PostgreSQL (or SQLite for development)
- Virtual environment activated

### Installation Steps

1. **Clone/Setup Project**
```bash
cd c:\Users\Tunde\Desktop\EduCore
```

2. **Create Virtual Environment** (if not done)
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Create Superuser**
```bash
python manage.py createsuperuser
# Follow prompts to create admin account
```

5. **Run Migrations**
```bash
python manage.py migrate
```

6. **Create Dummy Data** (Optional)
```bash
python manage.py shell < scripts/populate_dummy_data.py
```

7. **Start Development Server**
```bash
python manage.py runserver
```

8. **Access Application**
```
http://localhost:8000
```

---

## Access Points

### Admin Panel
- **URL:** http://localhost:8000/admin-panel/
- **Purpose:** User management, system configuration, KPI dashboards
- **Features:**
  - Create/edit/delete users
  - View system metrics
  - Change password
  - User activity logs

### Django Admin (Raw)
- **URL:** http://localhost:8000/admin/
- **Login:** Use superuser credentials
- **Purpose:** Direct database admin, model CRUD

---

## Feature Testing Checklist

### User Management
- [ ] Login with admin credentials
- [ ] Create new staff user
- [ ] Edit user details
- [ ] Delete user (non-self)
- [ ] Change password
- [ ] Cannot delete own account
- [ ] Logout

### Student Management
- [ ] Enroll new student
- [ ] Upload student photo
- [ ] Assign guardians
- [ ] View student detail
- [ ] Edit student info
- [ ] View student dashboard

### Academic System
- [ ] Create subject
- [ ] Edit subject
- [ ] Add academic score
- [ ] View score list (filtered by term)
- [ ] View class results
- [ ] View student report card

### Finance System
- [ ] Create fee definition
- [ ] Assign fee to class
- [ ] View fee list
- [ ] Record payment
- [ ] View payment history
- [ ] View outstanding fees
- [ ] View financial dashboard

### Dashboards
- [ ] Admin dashboard shows all metrics
- [ ] Finance dashboard shows income/outstanding
- [ ] Student dashboard shows profile & fees
- [ ] Academic dashboard displays options

---

## Data Model Relationships

```
User (Django built-in)
└── Permissions, Groups

AcademicYear (2024/2025)
├── Terms (1st, 2nd, 3rd)
├── Classes (linked via AcademicYear)
└── Fees (linked per term)

School
├── Classes
│   ├── Students
│   │   ├── Guardians (M:M)
│   │   ├── StudentFees
│   │   │   ├── Fee
│   │   │   └── Payments
│   │   └── Scores
│   │       └── Subject
│   └── Subjects

Finance
├── Fee (per term/year)
├── FeeAssignment (class levels)
├── StudentFee (per student)
└── FeePayment (recorded)

Academics
├── Subject
├── Score (per student/subject/term)
└── Term
```

---

## Common Workflows

### Enrollment Flow
1. Go to Students > Enrollment
2. Select School and Class
3. Enter student details
4. Upload photo (optional)
5. Select guardians
6. Submit
7. System generates admission_number
8. Confirm success

### Grade Entry Flow
1. Go to Academics > Add Score
2. Select Subject and Term
3. Select Exam Type (MIDTERM/FINAL/MOCK)
4. Enter scores for each student
5. Select Grade (A/B/C/D/F)
6. Submit
7. View in Score List or Report Card

### Fee Collection Flow
1. Finance > Add Fee
2. Define fee amount, type, term
3. Finance > Assign Fees
4. Select class level to apply
5. System auto-assigns StudentFee
6. Finance > Add Payment
7. Select student and enter amount
8. Receipt auto-generated
9. Mark as paid

---

## Troubleshooting

### Django Shell Issues
**Problem:** Cannot run scripts in shell
**Solution:**
```bash
# Direct execution
python manage.py shell
>>> exec(open('scripts/populate_dummy_data.py').read())
```

### Database Lock
**Problem:** "Database locked" error
**Solution:**
```bash
# Re-run migrations
python manage.py migrate --flush
python manage.py migrate
```

### Missing Migrations
**Problem:** "No such table" error
**Solution:**
```bash
# Create migrations for changes
python manage.py makemigrations

# Apply them
python manage.py migrate

# Check status
python manage.py showmigrations
```

### Template Not Found
**Problem:** "Template does not exist"
**Solution:**
- Check TEMPLATES setting in settings.py
- Verify template file exists at declared path
- Check template app_directories setting

### Import Errors
**Problem:** "ModuleNotFoundError"
**Solution:**
- Verify app in INSTALLED_APPS
- Check import path spelling
- Restart development server

---

## Performance Optimization

### Database Queries
- Use `select_related()` for ForeignKey
- Use `prefetch_related()` for M2M and reverse FK
- Add database indexes for frequently filtered fields

### Caching
- Implement Django cache for dashboards
- Cache term/year lists (infrequently change)
- Cache aggregated metrics

### Static Files
```bash
python manage.py collectstatic
```

---

## Deployment Notes

### Production Checklist
- [ ] DEBUG = False in settings
- [ ] ALLOWED_HOSTS configured
- [ ] SECRET_KEY unique and secure
- [ ] Database backed up
- [ ] Static files collected
- [ ] Media files directory writable
- [ ] Email configured for notifications
- [ ] Logging configured
- [ ] Security headers set
- [ ] HTTPS enabled

### Docker (Optional)
Create `Dockerfile`:
```dockerfile
FROM python:3.13
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t educore .
docker run -p 8000:8000 educore
```

---

## API Endpoints Reference

### Authentication
- `POST /login/` - User login
- `GET /logout/` - User logout

### Admin Panel
- `GET /admin-panel/` - Dashboard
- `GET/POST /admin-panel/users/` - User management
- `GET/POST /admin-panel/change-password/` - Password change

### Students
- `GET /students/` - Student dashboard
- `GET/POST /students/enrollment/` - Student enrollment
- `GET /students/<id>/` - Student detail
- `GET /students/report-card/` - Report card view

### Finance
- `GET /finance/` - Finance dashboard
- `GET/POST /finance/fee/add/` - Add fee
- `GET /finance/fee/<id>/edit/` - Edit fee
- `GET /finance/fee/` - Fee list
- `GET/POST /finance/payment/add/` - Record payment
- `GET /finance/payment/` - Payment list
- `GET /finance/outstanding/` - Outstanding fees

### Academics
- `GET /academics/` - Academics dashboard
- `GET/POST /academics/subject/add/` - Add subject
- `GET /academics/subject/<id>/edit/` - Edit subject
- `GET /academics/subject/` - Subject list
- `GET/POST /academics/score/add/` - Add score
- `GET /academics/score/<id>/edit/` - Edit score
- `GET /academics/score/` - Score list
- `GET /academics/class-result/<term_id>/<class_id>/` - Class results
- `GET /academics/report-card/` - Student report card

---

## Useful Django Commands

```bash
# Database operations
python manage.py migrate
python manage.py makemigrations
python manage.py showmigrations
python manage.py sqlmigrate app migration_name

# Data operations
python manage.py loaddata fixture.json
python manage.py dumpdata app.Model > backup.json
python manage.py flush  # Clears all data

# User operations
python manage.py createsuperuser
python manage.py changepassword username

# Development
python manage.py runserver
python manage.py shell
python manage.py dbshell
python manage.py test
python manage.py collectstatic

# Cleanup
python manage.py cleanup
python manage.py clearsessions
```

---

## File Structure Reference

```
EduCore/
├── manage.py                    # Django CLI
├── requirements.txt             # Dependencies
├── README.md
├── DEVELOPMENT_PROGRESS.md      # This comprehensive doc
│
├── core/                        # Project settings
│   ├── settings.py             # Main config
│   ├── urls.py                 # URL routing
│   ├── views.py                # Admin views
│   ├── admin_urls.py           # Admin panel URLs
│   └── wsgi.py
│
├── apps/                        # Application modules
│   ├── core/                   # Core app init
│   ├── schools/                # School & class models
│   ├── students/               # Student & guardian models
│   ├── academics/              # Score & subject models
│   ├── finance/                # Fee & payment models
│   └── migrations/             # Database migrations
│
├── templates/                   # HTML templates
│   ├── base.html               # Base template
│   ├── admin_panel/            # Admin pages
│   ├── students/               # Student pages
│   ├── academics/              # Academic pages
│   ├── finance/                # Financial pages
│   └── navbar.html             # Navigation
│
├── static/                      # Static assets
│   ├── css/style.css
│   └── js/main.js
│
├── media/                       # User uploads
│   └── receipts/
│
├── scripts/
│   └── populate_dummy_data.py  # Test data generator
│
└── db.sqlite3 / PostgreSQL DB   # Database file
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024 | Initial release - Core features |
| 0.9 | 2024 | Beta - Term/Year refactor |
| 0.1 | 2024 | Project initialization |

---

## Contact & Support

For issues or questions:
1. Check DEVELOPMENT_PROGRESS.md for architecture
2. Review inline code comments
3. Check Django/app-specific documentation
4. Debug with Django shell: `python manage.py shell`

---

**Last Updated:** 2024  
**Status:** Production Ready (With Testing)
