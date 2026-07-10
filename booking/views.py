from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BusPassForm, ComplaintForm, LoginForm, SignupForm, StudentPassForm, TicketForm
from .models import Bus, BusPass, Complaint, StudentPass, Ticket


SAMPLE_BUSES = [
    {
        'bus_number': 'BLU-101',
        'route_name': 'Central Station to Tech Park',
        'start_point': 'Central Station',
        'stop_1': 'City Mall',
        'stop_2': 'University Gate',
        'end_point': 'Tech Park',
        'total_seats': 42,
        'booked_seats': 24,
    },
    {
        'bus_number': 'BLU-204',
        'route_name': 'Airport Road Express',
        'start_point': 'Old Bus Stand',
        'stop_1': 'Metro Circle',
        'stop_2': 'Airport Road',
        'end_point': 'North Terminal',
        'total_seats': 36,
        'booked_seats': 36,
    },
    {
        'bus_number': 'BLU-318',
        'route_name': 'Market Link Service',
        'start_point': 'East Depot',
        'stop_1': 'Market Square',
        'stop_2': 'Hospital Junction',
        'end_point': 'West End',
        'total_seats': 40,
        'booked_seats': 11,
    },
]


def ensure_sample_buses():
    for data in SAMPLE_BUSES:
        Bus.objects.get_or_create(bus_number=data['bus_number'], defaults=data)


def route_points_for_bus(bus):
    if not bus:
        return []
    return [point for point in [bus.start_point, bus.stop_1, bus.stop_2, bus.end_point] if point]


def tracker_steps_for_ticket(ticket):
    points = route_points_for_bus(ticket.bus)
    start_index = points.index(ticket.from_stop) if ticket.from_stop in points else 0
    end_index = points.index(ticket.to_stop) if ticket.to_stop in points else len(points) - 1
    if end_index < start_index:
        start_index, end_index = 0, len(points) - 1
    journey_points = points[start_index:end_index + 1]
    if not journey_points:
        journey_points = [ticket.from_stop, ticket.to_stop]
    active_step = min(1, len(journey_points) - 1)
    return journey_points, active_step


def home(request):
    return render(request, 'welcome.html')


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully. You can book your journey now.')
            return redirect('booking')
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})


class UserLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = LoginForm


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def booking_view(request):
    ensure_sample_buses()
    buses = Bus.objects.all()
    recent_tickets = Ticket.objects.filter(user=request.user).select_related('bus').order_by('-booked_at')[:3]
    return render(request, 'booking.html', {
        'buses': buses,
        'recent_tickets': recent_tickets,
        'ticket_count': Ticket.objects.filter(user=request.user).count(),
        'pass_count': BusPass.objects.filter(user=request.user).count() + StudentPass.objects.filter(user=request.user).count(),
    })


@login_required
def ticket_booking_view(request):
    ensure_sample_buses()
    form = TicketForm()
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            if ticket.bus.is_full:
                messages.error(request, 'Bus is Full. Please choose another bus.')
            else:
                ticket.user = request.user
                ticket.save()
                ticket.bus.booked_seats += 1
                ticket.bus.save(update_fields=['booked_seats'])
                messages.success(request, 'Ticket booked successfully. Track it from pickup to drop below.')
                return redirect('my_tickets')
    return render(request, 'ticket_booking.html', {
        'form': form,
        'buses': Bus.objects.all(),
    })


@login_required
def bus_pass_view(request):
    ensure_sample_buses()
    form = BusPassForm()
    if request.method == 'POST':
        form = BusPassForm(request.POST)
        if form.is_valid():
            bus_pass = form.save(commit=False)
            if bus_pass.bus.is_full:
                messages.error(request, 'Bus is Full. Please choose another bus for pass registration.')
            else:
                bus_pass.user = request.user
                bus_pass.save()
                messages.success(request, 'Bus pass request saved successfully.')
                return redirect('booking')
    return render(request, 'bus_pass.html', {'form': form, 'buses': Bus.objects.all()})


@login_required
def student_pass_view(request):
    ensure_sample_buses()
    form = StudentPassForm()
    if request.method == 'POST':
        form = StudentPassForm(request.POST)
        if form.is_valid():
            student_pass = form.save(commit=False)
            if student_pass.bus.is_full:
                messages.error(request, 'Bus is Full. Please choose another bus for student pass registration.')
            else:
                student_pass.user = request.user
                student_pass.save()
                messages.success(request, 'Student pass request saved successfully.')
                return redirect('booking')
    return render(request, 'student_pass.html', {'form': form, 'buses': Bus.objects.all()})


@login_required
def my_tickets_view(request):
    tickets = Ticket.objects.filter(user=request.user).select_related('bus').order_by('-booked_at')
    ticket_cards = []
    now = timezone.now()
    for ticket in tickets:
        journey_points, active_step = tracker_steps_for_ticket(ticket)
        ticket_cards.append({
            'ticket': ticket,
            'journey_points': journey_points,
            'active_step': active_step,
            'is_expired': ticket.expires_at and ticket.expires_at <= now,
        })
    return render(request, 'my_tickets.html', {'ticket_cards': ticket_cards})


@login_required
def ticket_tracking_view(request, ticket_id):
    ticket = get_object_or_404(Ticket.objects.select_related('bus'), id=ticket_id, user=request.user)
    journey_points, active_step = tracker_steps_for_ticket(ticket)
    return render(request, 'ticket_tracking.html', {
        'ticket': ticket,
        'journey_points': journey_points,
        'active_step': active_step,
    })


@login_required
def tracking_view(request):
    ensure_sample_buses()
    bus = Bus.objects.first()
    route_points = route_points_for_bus(bus)
    active_step = 2
    return render(request, 'tracking.html', {
        'bus': bus,
        'route_points': route_points,
        'active_step': active_step,
    })


@login_required
def complaints_view(request):
    general_form = ComplaintForm(prefix='general')
    women_form = ComplaintForm(prefix='women')

    if request.method == 'POST':
        section = request.POST.get('section')
        if section == 'general':
            general_form = ComplaintForm(request.POST, prefix='general')
            if general_form.is_valid():
                complaint = general_form.save(commit=False)
                complaint.section = 'general'
                complaint.user = request.user
                complaint.save()
                messages.success(request, 'General complaint submitted successfully.')
                return redirect('complaints')
        elif section == 'women_security':
            women_form = ComplaintForm(request.POST, prefix='women')
            if women_form.is_valid():
                complaint = women_form.save(commit=False)
                complaint.section = 'women_security'
                complaint.user = request.user
                complaint.save()
                messages.success(request, "Women's security report submitted successfully.")
                return redirect('complaints')

    recent_complaints = Complaint.objects.filter(user=request.user)[:5]
    return render(request, 'complaints.html', {
        'general_form': general_form,
        'women_form': women_form,
        'recent_complaints': recent_complaints,
    })


@login_required
def cancel_ticket_view(request, ticket_id):
    ticket = get_object_or_404(Ticket.objects.select_related('bus'), id=ticket_id, user=request.user)
    if request.method == 'POST':
        bus = ticket.bus
        bus.booked_seats = max(0, bus.booked_seats - 1)
        bus.save(update_fields=['booked_seats'])
        ticket.delete()
        messages.success(request, 'Your ticket has been cancelled and the seat is now free.')
        return redirect('my_tickets')
    return render(request, 'cancel_ticket.html', {'ticket': ticket})