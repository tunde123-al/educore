from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.conf import settings as django_settings
from apps.finance.models import StudentFee
from .forms import UserForm, UserProfileForm


@login_required
def profile(request):
    user = request.user
    profile = getattr(user, 'profile', None)

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_obj = profile_form.save(commit=False)
            profile_obj.user = user
            profile_obj.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        user_form = UserForm(instance=user)
        profile_form = UserProfileForm(instance=profile)

    context = {
        'user': user,
        'profile': profile,
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def settings(request):
    user = request.user
    school = user.get_school() if hasattr(user, 'get_school') else getattr(user, 'school', None)

    fee_filter = {'student__school': school} if school else {}
    total_due = StudentFee.objects.filter(is_paid=False, **fee_filter).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
    total_paid = StudentFee.objects.filter(is_paid=True, **fee_filter).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
    students_owing = StudentFee.objects.filter(is_paid=False, **fee_filter).values('student').distinct().count()

    context = {
        'total_due': total_due,
        'total_paid': total_paid,
        'students_owing': students_owing,
        'currency_symbol': getattr(django_settings, 'CURRENCY_SYMBOL', '₦'),
    }
    return render(request, 'accounts/settings.html', context)