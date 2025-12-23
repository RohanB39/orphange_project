from django.contrib import admin
from .models import Child, Staff, Adopter, Adoption

admin.site.register(Adopter)
admin.site.register(Adoption)