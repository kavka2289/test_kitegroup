from django.urls import path

from . import api, views

app_name = 'leads'

urlpatterns = [
    path('', views.lead_list, name='list'),
    path('new/', views.lead_create, name='create'),
    path('api/leads/', api.crm_leads, name='api_leads'),
    path('<int:pk>/status/', views.lead_update_status, name='update_status'),
]
