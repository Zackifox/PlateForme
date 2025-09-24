## 9. Views Accounts (accounts/views.py)

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from .forms import UserRegistrationForm, UserProfileForm
from .models import UserProfile
from courses.models import TelechargementCours, FavoriCours

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Votre compte a été créé avec succès!')
            return redirect('courses:home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile(request):
    user_profile = request.user.profile
    
    # Statistiques de l'utilisateur
    stats = {
        'total_favoris': FavoriCours.objects.filter(user=request.user).count(),
        'total_telechargements': TelechargementCours.objects.filter(user=request.user).count(),
    }
    
    # Derniers téléchargements
    derniers_telechargements = TelechargementCours.objects.filter(
        user=request.user
    ).select_related('cours__niveau__filiere__universite').order_by('-date_telechargement')[:5]
    
    # Derniers favoris
    derniers_favoris = FavoriCours.objects.filter(
        user=request.user
    ).select_related('cours__niveau__filiere__universite').order_by('-created_at')[:5]
    
    context = {
        'user_profile': user_profile,
        'stats': stats,
        'derniers_telechargements': derniers_telechargements,
        'derniers_favoris': derniers_favoris,
    }
    
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    user_profile = request.user.profile
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=user_profile)
    
    return render(request, 'accounts/edit_profile.html', {'form': form})

@login_required
def mes_telechargements(request):
    telechargements = TelechargementCours.objects.filter(
        user=request.user
    ).select_related('cours__niveau__filiere__universite').order_by('-date_telechargement')
    
    from django.core.paginator import Paginator
    paginator = Paginator(telechargements, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'accounts/mes_telechargements.html', {
        'telechargements': page_obj
    })
