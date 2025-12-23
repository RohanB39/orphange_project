from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    path('add/', views.add_child, name='add_child'),
    path('view/', views.view_children, name='view_children'),

    path('staff/add/', views.add_staff, name='add_staff'),
    path('staff/view/', views.view_staff, name='view_staff'),

    path('adoption/add/', views.add_adoption, name='add_adoption'),
    path('adoption/view/', views.view_adoptions, name='view_adoptions'),
    path('adoption/update/<int:adoption_id>/<str:status>/', 
     views.update_adoption_status, 
     name='update_adoption_status'),
    
    path(
    'adoption/certificate/<int:adoption_id>/',
    views.adoption_certificate,
    name='adoption_certificate'
),
]