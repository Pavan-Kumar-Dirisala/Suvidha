from django.shortcuts import redirect

def citizen_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get("citizen_id"):
            return redirect("entry")
        return view_func(request, *args, **kwargs)
    return wrapper
