from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Child, Staff
from .models import Adopter, Adoption
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from django.contrib.auth.decorators import user_passes_test

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

def add_child(request):
    if request.method == 'POST':
        name = request.POST['name']
        age = request.POST['age']
        gender = request.POST['gender']
        Child.objects.create(name=name, age=age, gender=gender)
        return redirect('view_children')
    return render(request, 'add_child.html')

def view_children(request):
    children = Child.objects.all()
    return render(request, 'view_children.html', {'children': children})

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        User.objects.create_user(username=username, password=password)
        return redirect('login')

    return render(request, 'register.html')

def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def add_staff(request):
    if request.method == 'POST':
        name = request.POST['name']
        role = request.POST['role']
        contact = request.POST['contact']
        Staff.objects.create(name=name, role=role, contact=contact)
        return redirect('view_staff')

    return render(request, 'add_staff.html')


@login_required
def view_staff(request):
    staff = Staff.objects.all()
    return render(request, 'view_staff.html', {'staff': staff})

@login_required
def add_adoption(request):
    # EXCLUDE children already approved for adoption
    adopted_children = Adoption.objects.filter(
        status='Approved'
    ).values_list('child_id', flat=True)

    children = Child.objects.exclude(id__in=adopted_children)
    adopters = Adopter.objects.all()

    if request.method == 'POST':
        child_id = request.POST['child']
        adopter_id = request.POST['adopter']

        # SAFETY CHECK (double protection)
        already_adopted = Adoption.objects.filter(
            child_id=child_id,
            status='Approved'
        ).exists()

        if already_adopted:
            return render(request, 'add_adoption.html', {
                'children': children,
                'adopters': adopters,
                'error': 'This child is already adopted.'
            })

        Adoption.objects.create(
            child_id=child_id,
            adopter_id=adopter_id
        )
        return redirect('view_adoptions')

    return render(request, 'add_adoption.html', {
        'children': children,
        'adopters': adopters
    })

@login_required
def view_adoptions(request):
    status = request.GET.get('status')

    if status:
        adoptions = Adoption.objects.filter(status=status)
    else:
        adoptions = Adoption.objects.all()

    return render(request, 'view_adoptions.html', {
        'adoptions': adoptions,
        'selected_status': status
    })

@login_required
def update_adoption_status(request, adoption_id, status):
    adoption = Adoption.objects.get(id=adoption_id)
    adoption.status = status
    adoption.save()
    return redirect('view_adoptions')

@login_required
def adoption_certificate(request, adoption_id):
    adoption = Adoption.objects.get(id=adoption_id, status='Approved')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="adoption_certificate.pdf"'

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(300, 800, "ADOPTION CERTIFICATE")

    p.setFont("Helvetica", 12)
    p.drawString(100, 700, f"Child Name: {adoption.child.name}")
    p.drawString(100, 670, f"Adopter Name: {adoption.adopter.name}")
    p.drawString(100, 640, f"Adoption Date: {adoption.adoption_date}")

    p.drawString(100, 580, "This certifies that the above child has been legally adopted.")

    p.drawString(100, 500, "Authorized Signature")
    p.drawString(100, 480, "Orphanage Management")

    p.showPage()
    p.save()

    return response

def is_admin(user):
    return user.groups.filter(name='Admin').exists()

@user_passes_test(is_admin)
@login_required
def update_adoption_status(request, adoption_id, status):
    adoption = Adoption.objects.get(id=adoption_id)
    adoption.status = status
    adoption.save()
    return redirect('view_adoptions')

@user_passes_test(is_admin)
@login_required
def adoption_certificate(request, adoption_id):
    ...
