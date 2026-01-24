from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('verify/', views.code_verification, name='code_verification'),
    path('details/', views.participant_details, name='participant_details'),
    path('upload-excel/', views.upload_excel, name='upload_excel'),
    path('fetch-code-by-phone/', views.fetch_code_by_phone, name='fetch_code_by_phone'),
    path('fetch-code-by-phone-ui/', views.fetch_code_by_phone_ui, name='fetch_code_by_phone_ui'),
    path('recent-activity/', views.recent_activity_api, name='recent_activity_api'),
]
