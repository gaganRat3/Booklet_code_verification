
from django.contrib import admin
from django.http import HttpResponse
import openpyxl
from .models import BookletCode


def export_to_excel(modeladmin, request, queryset):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "BookletCodes"
    # Header
    headers = ['code', 'user_name', 'mobile', 'city', 'booklet_status', 'taken_by', 'taken_at', 'created_at']
    ws.append(headers)
    # Data rows
    for obj in queryset:
        ws.append([
            obj.code,
            obj.user_name,
            obj.mobile,
            obj.city,
            obj.booklet_status,
            obj.taken_by,
            obj.taken_at.strftime('%Y-%m-%d %H:%M:%S') if obj.taken_at else '',
            obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
        ])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=booklet_codes.xlsx'
    wb.save(response)
    return response

export_to_excel.short_description = "Export selected to Excel"

@admin.register(BookletCode)
class BookletCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'user_name', 'mobile', 'city', 'booklet_type', 'booklet_status', 'taken_by', 'taken_at', 'created_at')
    list_filter = ('booklet_status', 'city', 'booklet_type')
    search_fields = ('code', 'user_name', 'mobile', 'city', 'taken_by')
    ordering = ('-created_at',)
    actions = [export_to_excel]
