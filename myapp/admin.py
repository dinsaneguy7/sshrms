from django.contrib import admin
from .models import Employee, Department, Attendance, Holiday

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('emp_id', 'first_name', 'last_name', 'department', 'designation')
    search_fields = ('emp_id', 'first_name', 'last_name')

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'status')
    list_filter = ('date', 'status')

@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('date',)
