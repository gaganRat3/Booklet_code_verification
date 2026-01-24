def fetch_code_by_phone_ui(request):
    return render(request, 'fetch_code_by_phone.html')
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from django.db import transaction
from .models import BookletCode
from django.db.models import Q
import pandas as pd
from django.contrib import messages

# Real-time recent activity API
from django.http import JsonResponse

def recent_activity_api(request):
    recent_activity = BookletCode.objects.order_by('-taken_at', '-created_at')[:5]
    data = [
        {
            "user_name": item.user_name,
            "taken_at": item.taken_at.strftime("%Y-%m-%d %H:%M") if item.taken_at else "",
        }
        for item in recent_activity
    ]
    return JsonResponse({"recent_activity": data})

@csrf_exempt
def fetch_code_by_phone(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        phone = request.POST.get('phone', '').strip()
        if not phone:
            return JsonResponse({'success': False, 'error': 'Phone number required'}, status=400)
        codes = list(BookletCode.objects.filter(mobile=phone).values('code', 'user_name', 'city', 'booklet_type', 'booklet_status'))
        if not codes:
            return JsonResponse({'success': False, 'error': 'No booklet found for this phone'}, status=404)
        return JsonResponse({'success': True, 'results': codes})
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


def dashboard(request):
    from django.utils import timezone
    from datetime import datetime
    today = timezone.now().date()
    validated_today = BookletCode.objects.filter(booklet_status='TAKEN', taken_at__date=today).count()
    pending = BookletCode.objects.filter(booklet_status='NOT_TAKEN').count()
    # For 'Issues', let's count booklets with missing user_name, mobile, or city as an example
    issues = BookletCode.objects.filter(
        (Q(user_name__isnull=True) | Q(user_name='')) |
        (Q(mobile__isnull=True) | Q(mobile='')) |
        (Q(city__isnull=True) | Q(city=''))
    ).count()
    recent_activity = BookletCode.objects.order_by('-taken_at', '-created_at')[:2]
    context = {
        'validated_today': validated_today,
        'pending': pending,
        'issues': issues,
        'recent_activity': recent_activity,
    }
    return render(request, 'dashboard.html', context)


@csrf_exempt
def code_verification(request):
    from .models import BookletCode
    context = {}
    if request.method == 'GET':
        code = request.GET.get('code', '').strip()
    elif request.method == 'POST':
        code = request.POST.get('code', '').strip()
    else:
        code = ''

    # Add recent activity (last 5 actions)
    recent_activity = BookletCode.objects.order_by('-taken_at', '-created_at')[:5]
    context['recent_activity'] = recent_activity

    import re
    code_pattern = re.compile(r'^(\d{5}|[a-zA-Z]\d{5})$')
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        # AJAX POST
        if not code_pattern.match(code):
            return JsonResponse({'success': False, 'error': 'Invalid Code'}, status=400)
        try:
            booklet = BookletCode.objects.get(code=code)
        except BookletCode.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Invalid Code'}, status=404)
        if booklet.booklet_status == 'TAKEN':
            return JsonResponse({'success': False, 'error': 'This booklet has already been taken', 'used': True})
        return JsonResponse({
            'success': True,
            'user_name': booklet.user_name,
            'mobile': booklet.mobile,
            'city': booklet.city,
            'status': booklet.booklet_status,
            'booklet_type': booklet.booklet_type,
        })
    elif request.method in ['GET', 'POST']:
        # Normal GET or POST (non-AJAX)
        if code:
            if not code_pattern.match(code):
                context['error'] = 'Invalid Code'
            else:
                try:
                    booklet = BookletCode.objects.get(code=code)
                    if booklet.booklet_status == 'TAKEN':
                        context['error'] = 'This booklet has already been taken'
                        context['used'] = True
                    else:
                        context['success'] = True
                        context['user_name'] = booklet.user_name
                        context['mobile'] = booklet.mobile
                        context['city'] = booklet.city
                        context['status'] = booklet.booklet_status
                        context['booklet_type'] = booklet.booklet_type
                        context['code'] = code
                except BookletCode.DoesNotExist:
                    context['error'] = 'Invalid Code'
        return render(request, 'code_verification.html', context)



def participant_details(request):
    import re
    code_pattern = re.compile(r'^(\d{5}|[a-zA-Z]\d{5})$')
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        taken_by = request.POST.get('taken_by', '').strip()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            # AJAX request
            if not code_pattern.match(code) or not taken_by:
                return JsonResponse({'success': False, 'error': 'Invalid input'}, status=400)
            try:
                with transaction.atomic():
                    booklet = BookletCode.objects.select_for_update().get(code=code)
                    if booklet.booklet_status == 'TAKEN':
                        return JsonResponse({'success': False, 'error': 'This booklet has already been taken', 'used': True})
                    booklet.booklet_status = 'TAKEN'
                    booklet.taken_by = taken_by
                    booklet.taken_at = timezone.now()
                    booklet.save()
            except BookletCode.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Invalid Code'}, status=404)
            return JsonResponse({
                'success': True,
                'taken_by': booklet.taken_by,
                'taken_at': booklet.taken_at.strftime('%Y-%m-%d %H:%M:%S'),
            })
        else:
            # Normal form POST (non-AJAX)
            context = {}
            if not code_pattern.match(code) or not taken_by:
                context['error'] = 'Invalid input'
            else:
                try:
                    with transaction.atomic():
                        booklet = BookletCode.objects.select_for_update().get(code=code)
                        if booklet.booklet_status == 'TAKEN':
                            context['error'] = 'This booklet has already been taken'
                        else:
                            booklet.booklet_status = 'TAKEN'
                            booklet.taken_by = taken_by
                            booklet.taken_at = timezone.now()
                            booklet.save()
                            context['success'] = True
                            context['taken_by'] = booklet.taken_by
                            context['taken_at'] = booklet.taken_at
                            context['user_name'] = booklet.user_name
                            context['mobile'] = booklet.mobile
                            context['city'] = booklet.city
                            context['status'] = booklet.booklet_status
                            context['booklet_type'] = booklet.booklet_type
                except BookletCode.DoesNotExist:
                    context['error'] = 'Invalid Code'
            return render(request, 'code_verification.html', context)
    # Fallback for GET: render details page
    code = request.GET.get('code', '').strip()
    context = {}
    if code and code_pattern.match(code):
        try:
            booklet = BookletCode.objects.get(code=code)
            context['user_name'] = booklet.user_name
            context['mobile'] = booklet.mobile
            context['city'] = booklet.city
            context['status'] = booklet.booklet_status
            context['booklet_type'] = booklet.booklet_type
        except BookletCode.DoesNotExist:
            context['error'] = 'Invalid Code'
    return render(request, 'participant_details.html', context)


def upload_excel(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        try:
            # Clear all existing codes before uploading new ones
            BookletCode.objects.all().delete()
            deletion_message = "All previous data has been deleted. Only the new uploaded Excel data is now stored."
            df = pd.read_excel(excel_file)
            for _, row in df.iterrows():
                BookletCode.objects.create(
                    code=str(row['code']).zfill(5),
                    user_name=row['user_name'],
                    mobile=str(row['mobile']),
                    city=row['city'],
                    booklet_type=row.get('booklet_type', 'GENERAL'),
                )
            messages.success(request, deletion_message)
            messages.success(request, "Excel data uploaded successfully!")
        except Exception as e:
            messages.error(request, f"Error uploading Excel: {e}")
        return render(request, 'upload_excel.html')
    return render(request, 'upload_excel.html')
