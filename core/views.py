from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash, logout
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.views import LoginView
from django.urls import reverse
from django.db.models import Sum

# import models for business metrics
from apps.students.models import Student
from apps.finance.models import FeePayment, StudentFee
from apps.academics.models import Score
from apps.core.models import School

User = get_user_model()

# Custom Login View
class CustomLoginView(LoginView):
    template_name = 'admin_panel/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        selected_role = self.request.POST.get('role', '').strip()
        if selected_role and selected_role != form.get_user().role:
            form.add_error(None, 'Choose the role assigned to this account.')
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        if self.request.user.is_staff or self.request.user.is_superuser:
            return reverse('admin_panel:dashboard')
        return reverse('students:dashboard')

# Admin Dashboard
@login_required
def admin_dashboard(request):
     # basic user stats
     total_users = User.objects.count()
     active_users = User.objects.filter(is_active=True).count()
     staff_users = User.objects.filter(is_staff=True).count()
     superusers = User.objects.filter(is_superuser=True).count()

     # business metrics
     total_students = Student.objects.count()
     total_income = FeePayment.objects.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
     total_outstanding = StudentFee.objects.filter(is_paid=False).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
     debtors_count = StudentFee.objects.filter(is_paid=False).values('student').distinct().count()
     results_count = Score.objects.count()

     context = {
         'total_users': total_users,
         'active_users': active_users,
         'staff_users': staff_users,
         'superusers': superusers,
         'total_students': total_students,
         'total_income': total_income,
         'total_outstanding': total_outstanding,
         'debtors_count': debtors_count,
         'results_count': results_count,
     }
     return render(request, 'admin_panel/dashboard.html', context)

# User Management
@login_required
def user_list(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'admin_panel/users/list.html', {'users': users})

@login_required
def user_add(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        role = request.POST.get('role', 'TEACHER')
        school_id = request.POST.get('school') or None
        is_staff = request.POST.get('is_staff') == 'on'
        is_superuser = request.POST.get('is_superuser') == 'on'
        is_active = request.POST.get('is_active') == 'on'
        
        # Validation
        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('admin_panel:user_add')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('admin_panel:user_add')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
            return redirect('admin_panel:user_add')
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=role,
            school_id=school_id,
            is_staff=is_staff,
            is_superuser=is_superuser,
            is_active=is_active
        )
        messages.success(request, f'User {username} created successfully')
        return redirect('admin_panel:user_list')
    
    return render(request, 'admin_panel/users/add.html', {
        'roles': User.ROLE_CHOICES,
        'schools': School.objects.all(),
    })

@login_required
def user_edit(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.is_active = request.POST.get('is_active') == 'on'
        user.is_staff = request.POST.get('is_staff') == 'on'
        user.is_superuser = request.POST.get('is_superuser') == 'on'
        user.save()
        
        messages.success(request, f'User {user.username} updated successfully')
        return redirect('admin_panel:user_list')
    
    return render(request, 'admin_panel/users/edit.html', {'user': user})

@login_required
def user_delete(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    # Prevent deleting yourself
    if user == request.user:
        messages.error(request, 'You cannot delete your own account!')
        return redirect('admin_panel:user_list')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted successfully')
        return redirect('admin_panel:user_list')
    
    return render(request, 'admin_panel/users/delete.html', {'user': user})

# Change Password
@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('admin_panel:dashboard')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'admin_panel/change_password.html', {'form': form})

# Custom Logout
def logout_view(request):
    logout(request)
    return render(request, 'admin_panel/logout.html')