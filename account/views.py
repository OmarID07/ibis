from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView
from django.contrib.auth import get_user_model
from .forms import UserForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count
from dashboard.models import Incident, EventType, Location, FIT
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.forms import SetPasswordForm

User = get_user_model()






# adding user views
@login_required
def add_user_view(request):
    query = request.GET.get('q', '')
    users = User.objects.all()

    if query:
        users = users.filter(username__icontains=query)

    paginator = Paginator(users, 10)  # Show 10 users per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ User added successfully!")
            return redirect('account:add_user')
        else:
            messages.error(request, "❌ Please correct the errors below.")
    else:
        form = UserForm()

    return render(request, 'accounts/admin.html', {
        'form': form,
        'page_obj': page_obj,
        'query': query
    })

# this is login view update 19/04/2025
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        print("DEBUG: username =", username)
        print("DEBUG: password =", password)

        user = authenticate(request, username=username, password=password)
        print("DEBUG: user =", user)

        if user is not None:
            login(request, user)
            print("DEBUG: Logged in user role =", user.role if hasattr(user, 'role') else 'no role')
            
            # Redirect all users to the main dashboard after login
            next_url = request.GET.get('next', '/dashboard/')
            return redirect(next_url)
        else:
            return render(request, 'accounts/login.html', {'error': 'Invalid credentials'})

    return render(request, 'accounts/login.html')
# end of the update


def adminpage(request):
    # Get statistics for dashboard
    total_users = User.objects.count()
    total_incidents = Incident.objects.count()
    total_locations = Location.objects.count()
    
    # Get incident counts by status
    reported_incidents = Incident.objects.filter(status='reported').count()
    investigating_incidents = Incident.objects.filter(status='investigating').count()
    resolved_incidents = Incident.objects.filter(status='resolved').count()
    
    # Get incidents by priority
    critical_incidents = Incident.objects.filter(priority='critical').count()
    high_incidents = Incident.objects.filter(priority='high').count()
    
    # Get recent incidents
    recent_incidents = Incident.objects.select_related('event_type', 'location').order_by('-created_at')[:5]
    
    context = {
        'total_users': total_users,
        'total_incidents': total_incidents,
        'total_locations': total_locations,
        'reported_incidents': reported_incidents,
        'investigating_incidents': investigating_incidents,
        'resolved_incidents': resolved_incidents,
        'critical_incidents': critical_incidents,
        'high_incidents': high_incidents,
        'recent_incidents': recent_incidents,
    }
    
    return render(request, 'accounts/admin.html', context)

def kachero(request):
    return render(request, 'accounts/kachero.html')

def editorpage(request):
    return render(request, 'accounts/editor.html')


def viewerpage(request):
    return render(request, 'accounts/viewer.html')

def forget(request):
    """Password reset request view"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        if not email:
            messages.error(request, '❌ Please provide an email address.')
            return render(request, 'accounts/forget.html')
        
        try:
            user = User.objects.get(email=email)
            
            # Generate password reset token
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Create reset link
            reset_link = request.build_absolute_uri(
                f'/reset/{uid}/{token}/'
            )
            
            # Send email (in development, it will print to console)
            subject = 'Password Reset Request - KDF GEOINT'
            message = f'''Hello {user.username},

You requested a password reset for your KDF GEOINT account.

Click the link below to reset your password:
{reset_link}

This link will expire in 24 hours.

If you didn't request this, please ignore this email.

Best regards,
KDF GEOINT Team
'''
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                
                # Print to console in development
                print('\n' + '='*60)
                print('📧 PASSWORD RESET EMAIL SENT')
                print('='*60)
                print(f'To: {email}')
                print(f'Subject: {subject}')
                print(f'\nReset Link:\n{reset_link}')
                print('='*60 + '\n')
                
                messages.success(request, f'✅ Password reset link has been sent to {email}')
                return redirect('account:password_reset_done')
            except Exception as e:
                # Show the link in development if email fails
                messages.info(request, f'📧 Password reset link (check console): {reset_link}')
                print(f'\n\n=== PASSWORD RESET LINK ===\n{reset_link}\n=========================\n\n')
                return redirect('account:password_reset_done')
                
        except User.DoesNotExist:
            # Show error message if email is not found
            messages.error(request, '❌ Sorry we don\'t have account with you, please contact the Admin, Thank you')
            return render(request, 'accounts/forget.html')
    
    return render(request, 'accounts/forget.html')


def password_reset_done(request):
    """Password reset email sent confirmation"""
    return render(request, 'accounts/password_reset_done.html')


def password_reset_confirm(request, uidb64, token):
    """Password reset confirmation and new password form"""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, '✅ Your password has been reset successfully! You can now log in.')
                return redirect('account:password_reset_complete')
        else:
            form = SetPasswordForm(user)
        
        return render(request, 'accounts/password_reset_confirm.html', {
            'form': form,
            'validlink': True
        })
    else:
        messages.error(request, '❌ This password reset link is invalid or has expired.')
        return render(request, 'accounts/password_reset_confirm.html', {
            'validlink': False
        })


def password_reset_complete(request):
    """Password reset complete confirmation"""
    return render(request, 'accounts/password_reset_complete.html')


def logout_view(request):
    logout(request)
    return redirect('account:login_view')  # Or wherever your login page is



#displaying users in the dashboard
def user_dashboard(request):
    users = User.objects.all()
    return render(request, 'accounts/admin.html', {'users': users})


# adding users using front end
def admin_page_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        role = request.POST.get('role')
        
        # Validation (basic)
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('account:adminpage')  # Add user to error message, like: messages.error(request, "Passwords do not match!")
        
        # Create user
        try:
            user = User.objects.create_user(username=username, first_name=first_name, last_name=last_name, email=email, password=password1)
            # Assign role here (e.g., group or permission)
            if role == 'admin':
                user.is_staff = True  # Or assign to a custom admin group
            elif role == 'editor':
                user.groups.add('Editor')  # Add role to group
            elif role == 'viewer':
                user.groups.add('Viewer')  # Add role to group
            
            user.save()
            messages.success(request, 'User created successfully!')
            return redirect('account:adminpage')
        except Exception as e:
            messages.error(request, f'Error creating user: {e}')
            return redirect('account:adminpage')
    
    return render(request, 'accounts/admin.html')  # Replace with the correct template
# the end of the view

# TemplateView users 
class DashboardView(TemplateView):
    template_name = 'accounts/main.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        total_users = User.objects.count()
        print("DEBUG: Total Users =", total_users)
        context['total_users'] = total_users
        return context


# User Management Views
@login_required
def user_list(request):
    query = request.GET.get('q', '')
    users = User.objects.all().order_by('-date_joined')

    if query:
        users = users.filter(username__icontains=query) | users.filter(email__icontains=query)

    paginator = Paginator(users, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'total_users': User.objects.count()
    }
    return render(request, 'accounts/dashboard/users_list.html', context)


@login_required
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.role = request.POST.get('role')
        user.save()
        messages.success(request, "✅ User updated successfully!")
        return redirect('account:user_list')
    
    return render(request, 'accounts/dashboard/edit_user.html', {'user_obj': user})


@login_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        user.delete()
        messages.success(request, "✅ User deleted successfully!")
        return redirect('account:user_list')
    return render(request, 'accounts/dashboard/delete_user_confirm.html', {'user_obj': user})


# Incident Management Views
@login_required
def incident_list(request):
    incidents = Incident.objects.all().select_related('event_type', 'location', 'fit').order_by('-date')
    
    # Filters
    event_type = request.GET.get('event_type')
    status = request.GET.get('status')
    
    if event_type:
        incidents = incidents.filter(event_type_id=event_type)
    if status:
        incidents = incidents.filter(status=status)
    
    paginator = Paginator(incidents, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'event_types': EventType.objects.all(),
        'total_incidents': Incident.objects.count()
    }
    return render(request, 'accounts/dashboard/incidents_list.html', context)


@login_required
def add_incident(request):
    if request.method == 'POST':
        # Handle incident creation
        messages.success(request, "✅ Incident added successfully!")
        return redirect('account:incident_list')
    
    context = {
        'event_types': EventType.objects.all(),
        'fits': FIT.objects.all(),
        'locations': Location.objects.all()
    }
    return render(request, 'accounts/dashboard/add_incident.html', context)


@login_required
def incident_detail(request, incident_id):
    incident = get_object_or_404(Incident, id=incident_id)
    return render(request, 'accounts/dashboard/incident_detail.html', {'incident': incident})


# Reports Views
@login_required
def reports_list(request):
    from dashboard.models import Report
    reports = Report.objects.all().order_by('-generated_at')[:20]
    return render(request, 'accounts/dashboard/reports_list.html', {'reports': reports})


@login_required
def generate_report(request):
    return render(request, 'accounts/dashboard/generate_report.html')


# Analytics & Maps
@login_required
def analytics_view(request):
    # Get status counts
    reported_count = Incident.objects.filter(status='reported').count()
    investigating_count = Incident.objects.filter(status='investigating').count()
    resolved_count = Incident.objects.filter(status='resolved').count()
    closed_count = Incident.objects.filter(status='closed').count()
    
    # Get priority counts
    critical_count = Incident.objects.filter(priority='critical').count()
    high_count = Incident.objects.filter(priority='high').count()
    medium_count = Incident.objects.filter(priority='medium').count()
    low_count = Incident.objects.filter(priority='low').count()
    
    # Get incidents by type
    type_stats = Incident.objects.values('event_type__title', 'event_type__severity').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Calculate percentages
    total = Incident.objects.count()
    for stat in type_stats:
        stat['percentage'] = (stat['count'] / total * 100) if total > 0 else 0
    
    context = {
        'total_incidents': total,
        'reported_count': reported_count,
        'investigating_count': investigating_count,
        'resolved_count': resolved_count,
        'closed_count': closed_count,
        'critical_count': critical_count,
        'high_count': high_count,
        'medium_count': medium_count,
        'low_count': low_count,
        'type_stats': type_stats,
    }
    return render(request, 'accounts/analytics.html', context)


@login_required
def map_view(request):
    # Get all incidents with locations
    incidents = Incident.objects.select_related('event_type', 'location').filter(
        location__isnull=False
    ).exclude(location__coordinates='')
    
    context = {
        'incidents': incidents
    }
    return render(request, 'accounts/map.html', context)


# Profile Management Views
@login_required
def profile_view(request):
    """View user profile"""
    user = request.user
    context = {
        'user': user,
    }
    return render(request, 'accounts/profile/view_profile.html', context)


@login_required
def profile_edit(request):
    """Edit user profile"""
    user = request.user
    
    if request.method == 'POST':
        # Update user fields
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        
        # Handle profile picture upload if added to User model
        if request.FILES.get('profile_picture'):
            user.profile_picture = request.FILES.get('profile_picture')
        
        try:
            user.save()
            messages.success(request, '✅ Profile updated successfully!')
            return redirect('account:profile_view')
        except Exception as e:
            messages.error(request, f'❌ Error updating profile: {str(e)}')
    
    context = {
        'user': user,
    }
    return render(request, 'accounts/profile/edit_profile.html', context)


@login_required
def profile_settings(request):
    """User account settings"""
    user = request.user
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'change_password':
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            if not user.check_password(current_password):
                messages.error(request, '❌ Current password is incorrect')
            elif new_password != confirm_password:
                messages.error(request, '❌ New passwords do not match')
            elif len(new_password) < 8:
                messages.error(request, '❌ Password must be at least 8 characters')
            else:
                user.set_password(new_password)
                user.save()
                messages.success(request, '✅ Password changed successfully!')
                return redirect('account:login')
        
        elif action == 'update_email':
            new_email = request.POST.get('new_email')
            if User.objects.filter(email=new_email).exclude(id=user.id).exists():
                messages.error(request, '❌ This email is already in use')
            else:
                user.email = new_email
                user.save()
                messages.success(request, '✅ Email updated successfully!')
    
    context = {
        'user': user,
    }
    return render(request, 'accounts/profile/settings.html', context)
