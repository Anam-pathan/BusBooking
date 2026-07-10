from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Bus(models.Model):
    bus_number = models.CharField(max_length=20, unique=True)
    route_name = models.CharField(max_length=120)
    start_point = models.CharField(max_length=80)
    end_point = models.CharField(max_length=80)
    stop_1 = models.CharField(max_length=80, blank=True)
    stop_2 = models.CharField(max_length=80, blank=True)
    total_seats = models.PositiveIntegerField(default=40)
    booked_seats = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['bus_number']

    def __str__(self):
        return f'{self.bus_number} - {self.route_name}'

    @property
    def available_seats(self):
        return max(self.total_seats - self.booked_seats, 0)

    @property
    def is_full(self):
        return self.available_seats <= 0


class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    passenger_name = models.CharField(max_length=100)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    from_stop = models.CharField(max_length=80)
    to_stop = models.CharField(max_length=80)
    seat_number = models.PositiveIntegerField(blank=True, null=True)
    booked_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=1)
        if not self.seat_number and self.bus_id:
            taken = set(
                Ticket.objects.filter(bus_id=self.bus_id)
                .exclude(pk=self.pk)
                .values_list('seat_number', flat=True)
            )
            for seat in range(1, self.bus.total_seats + 1):
                if seat not in taken:
                    self.seat_number = seat
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Ticket #{self.id} - {self.passenger_name}'
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    passenger_name = models.CharField(max_length=100)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    from_stop = models.CharField(max_length=80)
    to_stop = models.CharField(max_length=80)
    booked_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=1)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Ticket #{self.id} - {self.passenger_name}'


class BusPass(models.Model):
    DURATION_CHOICES = [
        ('weekly', 'Weekly Pass'),
        ('monthly', 'Monthly Pass'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    passenger_name = models.CharField(max_length=100)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.get_duration_display()} - {self.passenger_name}'


class StudentPass(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    student_name = models.CharField(max_length=100)
    student_id = models.CharField(max_length=50)
    institution = models.CharField(max_length=120)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Student Pass - {self.student_name}'


class Complaint(models.Model):
    COMPLAINT_TYPE_CHOICES = [
        ('general', 'General Complaint'),
        ('delay', 'Bus Delay'),
        ('staff', 'Staff Behaviour'),
        ('cleanliness', 'Cleanliness'),
        ('women_security', "Women's Security"),
        ('harassment', 'Harassment or Misconduct'),
        ('emergency', 'Emergency Safety Issue'),
    ]

    SECTION_CHOICES = [
        ('general', 'General Complaints'),
        ('women_security', "Women's Security"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    section = models.CharField(max_length=30, choices=SECTION_CHOICES)
    complaint_type = models.CharField(max_length=40, choices=COMPLAINT_TYPE_CHOICES)
    bus_number = models.CharField(max_length=20)
    description = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f'{self.get_section_display()} - {self.bus_number}'
