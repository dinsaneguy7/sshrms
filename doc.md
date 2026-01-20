# HR Management System (HRMS) Documentation

A centralized, web-based HR Management System built with Django to manage employee records, attendance, and payroll efficiently.

## 1. Project Purpose & Scope
The HRMS is designed to replace manual paperwork and unorganized spreadsheets. It provides a secure, single source of truth for employee data, automates complex monthly salary calculations based on attendance and holiday policies, and offers visual insights through a management dashboard.

## 2. Technical Stack
- **Backend:** Django 6.x / Python 3.13
- **Database:** SQLite (Relational, ensures data integrity via ForeignKeys)
- **Frontend:** HTML5, CSS3, Bootstrap 5 (Responsive Layout), Chart.js (Data Visualization)
- **Environment:** virtualenv (ssenv)

## 3. Directory & File Structure (Why they exist)

| File | Purpose | Reason |
| :--- | :--- | :--- |
| `models.py` | Database Schema | Defines the blueprint of our data (Employees, Departments, etc.). |
| `views.py` | Business Logic | The "brain" of the app. Processes data from models and passes it to templates. |
| `urls.py` | Routing | Maps specific URLs (like `/attendance/`) to the functions in `views.py`. |
| `forms.py` | Data Entry | Uses Django `ModelForm` to auto-generate secure HTML forms based on `models.py`. |
| `admin.py` | Admin Interface | Configures the built-in Django Admin portal for low-level database management. |
| `custom_filters.py` | Template Utils | Extends Django's HTML language to perform logic not possible by default (e.g., dict lookups). |

## 4. Database Models (`myapp/models.py`)

### `Department`
Stores organizational units. This prevents typo errors by allowing users to select a department from a dropdown rather than typing it manually.

### `Employee`
Stores complete profiles. It uses a `ForeignKey` to `Department`, meaning if a department name is updated, it automatically updates for all linked employees.

### `Attendance`
Tracks daily status. It uses a `unique_together` constraint on `(employee, date)` to strictly prevent duplicate entries for the same day, ensuring payroll accuracy.

### `Holiday`
Stores dates marked as company-wide holidays. This model is used to automatically grant paid credit to all employees regardless of their attendance status on that day.

## 5. Logic & Essential Functions (`myapp/views.py`)

### `dashboard(request)`
- **Aggregation Logic:** Uses Django's `Count` and `annotate` to group data for Chart.js.
- **Why:** To give management an "at-a-glance" view of workforce trends without scrolling through rows of data.

### `attendance_mark(request)`
- **Excel-Grid Logic:** Generates a 2D matrix of Employees vs. Days.
- **Holiday Blocking:** Checks the `Holiday` model; if a date is a holiday, it locks the cells using `not-allowed` CSS cursors and disables the JavaScript click handler.
- **Why:** To simulate the speed of an Excel sheet while enforcing the security of a database.

### `salary_summary(request)`
- **The "3-Day Paid Leave" Algorithm:** 
    - Counts `Present` days.
    - Counts `Leave` days but caps them at 3 per month (`min(leaves, 3)`).
    - Adds `Holiday` counts.
    - **Total Payable = Present + Paid Leaves + Holidays.**
- **Why:** To automate payroll and eliminate human error in calculating deductions.

## 6. Frontend Algorithms (JavaScript)

### 4-Click Cycle Algorithm
Located in `attendance_mark.html`. It detects the current status stored in a data attribute and rotates it:
`Blank` → `Present (P)` → `Absent (A)` → `Leave (L)` → `Blank`.
- **Reason:** Standard dropdowns are slow. This allows an admin to mark a whole department's attendance in seconds with minimal clicks.

## 7. How to Setup and Run
1. **Activate Environment:** `ssenv/Scripts/activate`
2. **Install Deps:** `pip install django`
3. **Database Setup:** 
   - `python manage.py makemigrations`
   - `python manage.py migrate`
4. **Create Admin:** `python manage.py createsuperuser`
5. **Run Server:** `python manage.py runserver`

---
*Created on January 20, 2026*
