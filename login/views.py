from django.shortcuts import render, redirect

def user_login(request):
    msg = ""
    if request.method == "POST":
        if request.POST.get("username") == "sarathi" and request.POST.get("password") == "2002":
            request.session["session-key"] = "%2z!?rF^B!NsP%qhDos23Lt}>iTtrBNh"
            return redirect("add_product")
        else:
            msg = "Login failed"

    return render(request, "login.html", {"MSG": msg})

def user_logout(request):
    request.session.pop("session-key", None)
    return redirect("/")
