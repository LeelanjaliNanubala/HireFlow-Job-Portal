"""Login, logout, registration, password reset and role-based redirect."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (LoginView, PasswordResetCompleteView, PasswordResetConfirmView,
                                       PasswordResetDoneView, PasswordResetView)
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from apps.common.utils import safe_next

from .permissions import role_required
from .services import remove_profile_picture, set_profile_picture

from .forms import (CandidateRegistrationForm, HireFlowPasswordResetForm, HireFlowSetPasswordForm, LoginForm,
                    ProfilePictureForm, RecruiterRegistrationForm)
from .models import User


def role_home(user):
    """URL name of the dashboard that matches the user's role."""
    if user.role == User.Role.ADMIN:
        return 'analytics:admin_dashboard'
    if user.role == User.Role.RECRUITER:
        return 'analytics:recruiter_dashboard'
    return 'candidates:dashboard'


@login_required
def dashboard_redirect(request):
    return redirect(role_home(request.user))


class HireFlowLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


def register_candidate(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    form = CandidateRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Welcome to HireFlow! Complete your profile to start applying.')
        return redirect('candidates:profile')
    return render(request, 'accounts/register_candidate.html', {'form': form})


def register_recruiter(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    form = RecruiterRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Welcome to HireFlow! Complete your company profile. '
                                  'An administrator must verify your company before you can publish jobs.')
        return redirect('companies:edit')
    return render(request, 'accounts/register_recruiter.html', {'form': form})


class HireFlowPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset_form.html'
    email_template_name = 'accounts/password_reset_email.txt'
    subject_template_name = 'accounts/password_reset_subject.txt'
    form_class = HireFlowPasswordResetForm
    success_url = reverse_lazy('accounts:password_reset_done')


class HireFlowPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class HireFlowPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    form_class = HireFlowSetPasswordForm
    success_url = reverse_lazy('accounts:password_reset_complete')


class HireFlowPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'


# ------------------------------------------------------------------ profile pictures
def _picture_home(user):
    return 'candidates:profile' if user.role == User.Role.CANDIDATE else 'accounts:profile'


@login_required
def account_profile(request):
    """Simple profile page (used by recruiters) with the profile picture controls."""
    return render(request, 'accounts/profile.html')


@role_required('candidate', 'recruiter')
@require_POST
def profile_picture_update(request):
    """Only ever changes the picture of the logged-in user (no user id is accepted from the browser)."""
    form = ProfilePictureForm(request.POST, request.FILES)
    if form.is_valid():
        set_profile_picture(request.user, form.cleaned_data['picture'])
        messages.success(request, 'Profile picture updated.')
    else:
        messages.error(request, ' '.join(form.errors.get('picture', ['Please choose an image file.'])))
    return redirect(safe_next(request, _picture_home(request.user)))


@role_required('candidate', 'recruiter')
@require_POST
def profile_picture_remove(request):
    if remove_profile_picture(request.user):
        messages.success(request, 'Profile picture removed.')
    return redirect(safe_next(request, _picture_home(request.user)))


@login_required
def avatar(request, user_id):
    """Serves a profile picture. Allowed for the owner and administrators only."""
    if request.user.pk != user_id and request.user.role != User.Role.ADMIN:
        raise PermissionDenied
    owner = get_object_or_404(User, pk=user_id)
    if not owner.profile_picture:
        raise Http404
    try:
        handle = owner.profile_picture.open('rb')
    except FileNotFoundError:
        raise Http404
    response = FileResponse(handle, content_type='image/jpeg')
    response['Cache-Control'] = 'private, max-age=300'
    return response
