from django.contrib import admin

from .models import Bus, BusPass, Complaint, StudentPass, Ticket

admin.site.register(Bus)
admin.site.register(Ticket)
admin.site.register(BusPass)
admin.site.register(StudentPass)
admin.site.register(Complaint)
