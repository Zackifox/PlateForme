## 7. URLs (courses/urls.py)

from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # Pages publiques
    path('', views.home, name='home'),
    path('universites/', views.universite_list, name='universite_list'),
    path('universite/<int:pk>/', views.universite_detail, name='universite_detail'),
    path('filiere/<int:pk>/', views.filiere_detail, name='filiere_detail'),
    path('niveau/<int:pk>/', views.niveau_detail, name='niveau_detail'),
    path('cours/<int:pk>/telecharger/', views.telecharger_cours, name='telecharger_cours'),
    path('cours/<int:pk>/favoris/', views.toggle_favoris, name='toggle_favoris'),
    
    # Pages utilisateur connecté
    path('mes-favoris/', views.mes_favoris, name='mes_favoris'),
    
    # Pages administrateur
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/cours/', views.admin_cours_list, name='admin_cours_list'),
    path('admin/cours/add/', views.admin_cours_add, name='admin_cours_add'),
    path('admin/cours/<int:pk>/edit/', views.admin_cours_edit, name='admin_cours_edit'),
    path('admin/cours/<int:pk>/delete/', views.admin_cours_delete, name='admin_cours_delete'),
    path('admin/universites/', views.admin_universite_list, name='admin_universite_list'),
    path('admin/universites/add/', views.admin_universite_add, name='admin_universite_add'),
]
