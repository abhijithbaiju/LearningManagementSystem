def user_role(request):
    """Safe context processor that provides the authenticated user's profile role.

    Returns {'user_role': 'teacher'|'student'|None} so templates can check role
    without directly accessing `user.profile` which can raise when missing.
    """
    role = None
    try:
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            profile = getattr(user, 'profile', None)
            if profile:
                role = getattr(profile, 'role', None)
    except Exception:
        role = None
    return {'user_role': role}
