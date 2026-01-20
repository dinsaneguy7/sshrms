from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Employee, Attendance, Department, Holiday
from .forms import EmployeeForm, DepartmentForm
from django.db.models import Count, Q
from datetime import date, timedelta
import calendar

def admin_check(user):
    """Checks if the user has staff privileges. Used for access control."""
    return user.is_staff

@login_required
@user_passes_test(admin_check)
def dashboard(request):
    """
    Main Analytics Dashboard.
    Calculates statistics for total employees and daily attendance.
    Generates data for Chart.js line and pie charts.
    """
    total_employees = Employee.objects.count()
    today = date.today()
    
    # Filter by month/year for analytics
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    
    present_today = Attendance.objects.filter(date=today, status='Present').count()
    absent_today = Attendance.objects.filter(date=today, status='Absent').count()
    
    # Data for line chart (Days of selected month)
    num_days = calendar.monthrange(year, month)[1]
    dates = []
    present_counts = []
    for day in range(1, num_days + 1):
        d = date(year, month, day)
        dates.append(d.strftime('%Y-%m-%d'))
        present_counts.append(Attendance.objects.filter(date=d, status='Present').count())
    
    # Data for pie chart (Department distribution)
    dept_data = Employee.objects.values('department__name').annotate(count=Count('id'))
    dept_labels = [item['department__name'] or 'No Department' for item in dept_data]
    dept_counts = [item['count'] for item in dept_data]

    context = {
        'total_employees': total_employees,
        'present_today': present_today,
        'absent_today': absent_today,
        'dates': dates,
        'present_counts': present_counts,
        'dept_labels': dept_labels,
        'dept_counts': dept_counts,
        'months': range(1, 13),
        'years': range(today.year - 5, today.year + 1),
        'selected_month': month,
        'selected_year': year,
    }
    return render(request, 'myapp/dashboard.html', context)

@login_required
@user_passes_test(admin_check)
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'myapp/department_list.html', {'departments': departments})

@login_required
@user_passes_test(admin_check)
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added successfully!')
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'myapp/department_form.html', {'form': form})

@login_required
@user_passes_test(admin_check)
def department_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    dept.delete()
    messages.success(request, 'Department removed!')
    return redirect('department_list')

@login_required
@user_passes_test(admin_check)
def employee_list(request):
    employees = Employee.objects.all()
    search = request.GET.get('search')
    dept_id = request.GET.get('dept')
    
    if search:
        employees = employees.filter(
            Q(first_name__icontains=search) | 
            Q(last_name__icontains=search) | 
            Q(emp_id__icontains=search)
        )
    if dept_id:
        employees = employees.filter(department_id=dept_id)
        
    departments = Department.objects.all()
    
    return render(request, 'myapp/employee_list.html', {
        'employees': employees,
        'departments': departments
    })

@login_required
@user_passes_test(admin_check)
def employee_add(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee added successfully!')
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'myapp/employee_form.html', {'form': form})

@login_required
@user_passes_test(admin_check)
def employee_edit(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee updated successfully!')
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'myapp/employee_form.html', {'form': form, 'object': employee})

@login_required
@user_passes_test(admin_check)
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    employee.delete()
    messages.success(request, 'Employee removed successfully!')
    return redirect('employee_list')

@login_required
@user_passes_test(admin_check)
def attendance_mark(request):
    """
    Renders the Excel-style interactive attendance grid.
    Handles two types of POST requests:
    1. Toggling a day as a company-wide Holiday.
    2. Cycling through attendance statuses for a specific employee/day.
    """
    today = date.today()
    # Default to current month/year if not provided
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    
    employees = Employee.objects.all()
    num_days = calendar.monthrange(year, month)[1]
    days = range(1, num_days + 1)
    
    if request.method == 'POST':
        if 'toggle_holiday' in request.POST:
            day = int(request.POST.get('day'))
            d = date(year, month, day)
            holiday, created = Holiday.objects.get_or_create(date=d)
            if not created:
                holiday.delete()
            return redirect(f"{request.path}?month={month}&year={year}")
            
        emp_id = request.POST.get('employee_id')
        day = int(request.POST.get('day'))
        status = request.POST.get('status')
        d = date(year, month, day)
        Attendance.objects.update_or_create(
            employee_id=emp_id, date=d,
            defaults={'status': status}
        )
        return redirect(f"{request.path}?month={month}&year={year}")

    # Prefetch attendance for the month
    attendance_records = Attendance.objects.filter(date__month=month, date__year=year)
    att_dict = {}
    for record in attendance_records:
        if record.employee_id not in att_dict:
            att_dict[record.employee_id] = {}
        att_dict[record.employee_id][record.date.day] = record.status

    holidays = Holiday.objects.filter(date__month=month, date__year=year).values_list('date__day', flat=True)

    context = {
        'employees': employees,
        'days': days,
        'att_dict': att_dict,
        'holidays': holidays,
        'months': range(1, 13),
        'years': range(today.year - 2, today.year + 1),
        'selected_month': month,
        'selected_year': year,
        'month_name': calendar.month_name[month]
    }
        
    return render(request, 'myapp/attendance_mark.html', context)

@login_required
@user_passes_test(admin_check)
def salary_summary(request):
    """
    Generates a monthly payroll report.
    Implements the 3-day paid leave logic and adds holiday credits.
    Formula: (Salary/30) * (Present + PaidLeaves + Holidays)
    """
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    
    employees = Employee.objects.all()
    summary = []
    
    # Get holidays for the month
    holiday_days = Holiday.objects.filter(date__month=month, date__year=year).values_list('date__day', flat=True)
    total_holidays = len(holiday_days)
    
    for emp in employees:
        # Count present days that are NOT holidays
        present_days = Attendance.objects.filter(
            employee=emp, 
            date__month=month, 
            date__year=year, 
            status='Present'
        ).exclude(date__day__in=holiday_days).count()
        
        # Count leave days that are NOT holidays
        leave_days = Attendance.objects.filter(
            employee=emp, 
            date__month=month, 
            date__year=year, 
            status='Leave'
        ).exclude(date__day__in=holiday_days).count()
        
        # 3 days paid leave logic (leaves on non-holidays)
        paid_leaves = min(leave_days, 3)
        
        # Total payable = Present(non-holiday) + PaidLeaves(non-holiday) + All Holidays
        payable_days = present_days + paid_leaves + total_holidays
        
        calculated_salary = (emp.salary / 30) * payable_days
        
        summary.append({
            'employee': emp,
            'present_days': present_days,
            'leave_days': leave_days,
            'holiday_days': total_holidays,
            'paid_leaves_used': paid_leaves,
            'payable_days': payable_days,
            'calculated_salary': round(calculated_salary, 2)
        })
        
    return render(request, 'myapp/salary_summary.html', {
        'summary': summary,
        'month_name': calendar.month_name[month],
        'year': year,
        'months': range(1, 13),
        'years': range(today.year - 2, today.year + 1),
        'selected_month': month,
        'selected_year': year,
    })
