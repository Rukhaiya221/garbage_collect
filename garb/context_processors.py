from garb.models import UserProfile


def navigation(request):
    role = None
    if request.user.is_authenticated:
        try:
            role = request.user.profile.role
        except UserProfile.DoesNotExist:
            pass
    return {'nav_role': role}
