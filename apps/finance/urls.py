from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    path('fees/', views.fee_list, name='fee_list'),
    path('fees/add/', views.fee_add, name='fee_add'),
    path('fees/<int:fee_id>/edit/', views.fee_edit, name='fee_edit'),
    path('fees/<int:fee_id>/delete/', views.fee_delete, name='fee_delete'),
    path('assign/', views.assign_fees, name='assign_fees'),
    path('outstanding/', views.outstanding_fees, name='outstanding_fees'),
    path('mark-paid/<int:student_fee_id>/', views.mark_paid, name='mark_paid'),
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/add/', views.add_payment, name='add_payment'),
    path('payments/<int:payment_id>/', views.payment_detail, name='payment_detail'),
    path('payments/<int:payment_id>/receipt/', views.download_receipt, name='download_receipt'),
    path('payment/get-student-fees/', views.get_student_fees, name='get_student_fees'),
    path('expenses/', views.expenses, name='expenses'),
    path('reports/', views.financial_reports, name='reports'),
]

