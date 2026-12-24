"""Account business logic shared by web forms and the REST API."""
from django.db import transaction

from apps.candidates.models import CandidateProfile
from apps.companies.models import Company, RecruiterProfile

from .models import User


@transaction.atomic
def register_user(*, role, full_name, email, password, phone='', company_name='', designation='', sector=''):
    """Create a user plus the matching profile in ONE database transaction."""
    user = User.objects.create_user(email=email, password=password, full_name=full_name, role=role)
    if role == User.Role.CANDIDATE:
        CandidateProfile.objects.create(user=user, phone=phone)
    else:
        company = Company.objects.create(name=company_name, sector=sector)  # starts as "pending verification"
        RecruiterProfile.objects.create(user=user, company=company, designation=designation)
    return user


def set_profile_picture(user, content):
    """Store a new profile picture for `user` and delete the old file."""
    storage = user._meta.get_field('profile_picture').storage
    old_name = user.profile_picture.name if user.profile_picture else ''
    user.profile_picture.save('avatar.jpg', content, save=False)  # the real file name is random (see models.py)
    user.save(update_fields=['profile_picture', 'updated_at'])
    if old_name:
        storage.delete(old_name)


def remove_profile_picture(user):
    if not user.profile_picture:
        return False
    storage = user._meta.get_field('profile_picture').storage
    old_name = user.profile_picture.name
    user.profile_picture = ''
    user.save(update_fields=['profile_picture', 'updated_at'])
    storage.delete(old_name)
    return True
