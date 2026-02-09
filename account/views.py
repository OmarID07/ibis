from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import SignUpForm, LoginForm

# Create your views here.


def register(request):
    msg = None
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            msg = 'User created'
            return redirect('login_view')
        else:
            msg = 'Form is not valid'
    else:
        form = SignUpForm()
    return render(request, 'accounts/register.html', { 'form':form, 'msg':msg })


def login_view(request):
    form = LoginForm(request.POST or None)
    msg = None
    if request.method == 'POST':
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and user.is_admin:
                login(request, user)
                return redirect('account:adminpage')
            elif user is not None and user.is_customer:
                login(request, user)
                return redirect('account:customer')
            elif user is not None and user.is_employee:
                login(request, user)
                return redirect('account:employee')
            else:
                msg = 'invalid credentials'
        else:
            msg = 'error validating form'
    return render(request, 'accounts/login.html', {'form':form, 'msg':msg})


def adminpage(request):
    return render(request, 'accounts/admin.html')

def customer(request):
    return render(request, 'accounts/customer.html')


def employee(request):
    return render(request, 'accounts/employee.html')

def forget(request):
    return render(request, 'accounts/forget.html')  # Matches the file name

def logoutView(request):
    request.session.clear()
    return redirect('home')
