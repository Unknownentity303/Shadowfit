def celebration(request):
    """
    Pops a one-shot 'celebration' payload from the session (set after a
    workout is completed) so the next page render can show the XP / Level
    Up / Rank Up overlay with the cheering hunter animation.
    """
    if hasattr(request, 'session'):
        data = request.session.pop('celebration', None)
        if data:
            return {'celebration': data}
    return {}
