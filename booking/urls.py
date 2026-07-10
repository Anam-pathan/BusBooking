from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('booking/', views.booking_view, name='booking'),
    path('booking/ticket/', views.ticket_booking_view, name='ticket_booking'),
    path('booking/bus-pass/', views.bus_pass_view, name='bus_pass'),
    path('booking/student-pass/', views.student_pass_view, name='student_pass'),
    path('my-tickets/', views.my_tickets_view, name='my_tickets'),
    path('my-tickets/<int:ticket_id>/track/', views.ticket_tracking_view, name='ticket_tracking'),
    path('tracking/', views.tracking_view, name='tracking'),
    path('complaints/', views.complaints_view, name='complaints'),
    path('my-tickets/<int:ticket_id>/cancel/', views.cancel_ticket_view, name='cancel_ticket'),
]
