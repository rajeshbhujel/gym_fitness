from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils import timezone
from datetime import datetime, timedelta
from .models import (
    Member, Trainer, GymClass, Enrollment, Attendance, 
    Payment, Announcement, Contact
)


# ==================== HOME & PUBLIC VIEWS ====================

def home(request):
    """Home page view"""
    announcements = Announcement.objects.filter(
        is_active=True,
    ).filter(
        Q(expiry_date__isnull=True) | Q(expiry_date__gte=timezone.now().date())
    )[:3]
    
    trainers = Trainer.objects.filter(is_active=True)[:6]
    classes = GymClass.objects.filter(is_active=True)[:6]
    total_members = Member.objects.filter(is_active=True).count()
    total_trainers = Trainer.objects.filter(is_active=True).count()
    total_classes = GymClass.objects.filter(is_active=True).count()
    
    context = {
        'announcements': announcements,
        'trainers': trainers,
        'classes': classes,
        'total_members': total_members,
        'total_trainers': total_trainers,
        'total_classes': total_classes,
    }
    return render(request, 'gym_app/home.html', context)


def about(request):
    """About page view"""
    total_members = Member.objects.filter(is_active=True).count()
    total_trainers = Trainer.objects.filter(is_active=True).count()
    total_classes = GymClass.objects.filter(is_active=True).count()
    
    context = {
        'total_members': total_members,
        'total_trainers': total_trainers,
        'total_classes': total_classes,
    }
    return render(request, 'gym_app/about.html', context)


def contact(request):
    """Contact page view"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        Contact.objects.create(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message
        )
        messages.success(request, 'Your message has been sent successfully!')
        return redirect('contact')
    
    return render(request, 'gym_app/contact.html')


# ==================== AUTHENTICATION VIEWS ====================

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
        else:
            messages.error(request, 'Registration failed. Please check your information.')
    else:
        form = UserCreationForm()
    
    return render(request, 'gym_app/register.html', {'form': form})


def user_login(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'gym_app/login.html')


def user_logout(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


# ==================== MEMBER VIEWS ====================

@login_required
def member_list(request):
    """List all members"""
    members = Member.objects.filter(is_active=True)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        members = members.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    # Filter by membership type
    membership_type = request.GET.get('membership_type')
    if membership_type:
        members = members.filter(membership_type=membership_type)
    
    # Pagination
    paginator = Paginator(members, 10)
    page = request.GET.get('page')
    try:
        members = paginator.page(page)
    except PageNotAnInteger:
        members = paginator.page(1)
    except EmptyPage:
        members = paginator.page(paginator.num_pages)
    
    context = {
        'members': members,
        'search_query': search_query,
        'membership_type': membership_type,
    }
    return render(request, 'gym_app/member_list.html', context)


@login_required
def member_detail(request, member_id):
    """View member details"""
    member = get_object_or_404(Member, id=member_id)
    enrollments = Enrollment.objects.filter(member=member, status='active')
    payments = Payment.objects.filter(member=member)[:5]
    attendances = Attendance.objects.filter(member=member)[:10]
    
    context = {
        'member': member,
        'enrollments': enrollments,
        'payments': payments,
        'attendances': attendances,
    }
    return render(request, 'gym_app/member_detail.html', context)


@login_required
def member_create(request):
    """Create new member"""
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        date_of_birth = request.POST.get('date_of_birth')
        gender = request.POST.get('gender')
        membership_type = request.POST.get('membership_type')
        membership_start = request.POST.get('membership_start')
        membership_end = request.POST.get('membership_end')
        emergency_contact = request.POST.get('emergency_contact')
        emergency_phone = request.POST.get('emergency_phone')
        
        # Handle profile image
        profile_image = request.FILES.get('profile_image')
        
        member = Member.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            address=address,
            date_of_birth=date_of_birth,
            gender=gender,
            profile_image=profile_image,
            membership_type=membership_type,
            membership_start=membership_start,
            membership_end=membership_end,
            emergency_contact=emergency_contact,
            emergency_phone=emergency_phone,
        )
        
        messages.success(request, f'Member {member.full_name} created successfully!')
        return redirect('member_detail', member_id=member.id)
    
    return render(request, 'gym_app/member_form.html', {'action': 'Create'})


@login_required
def member_update(request, member_id):
    """Update member"""
    member = get_object_or_404(Member, id=member_id)
    
    if request.method == 'POST':
        member.first_name = request.POST.get('first_name')
        member.last_name = request.POST.get('last_name')
        member.email = request.POST.get('email')
        member.phone = request.POST.get('phone')
        member.address = request.POST.get('address')
        member.date_of_birth = request.POST.get('date_of_birth')
        member.gender = request.POST.get('gender')
        member.membership_type = request.POST.get('membership_type')
        member.membership_start = request.POST.get('membership_start')
        member.membership_end = request.POST.get('membership_end')
        member.emergency_contact = request.POST.get('emergency_contact')
        member.emergency_phone = request.POST.get('emergency_phone')
        
        if request.FILES.get('profile_image'):
            member.profile_image = request.FILES.get('profile_image')
        
        member.save()
        messages.success(request, f'Member {member.full_name} updated successfully!')
        return redirect('member_detail', member_id=member.id)
    
    context = {
        'member': member,
        'action': 'Update'
    }
    return render(request, 'gym_app/member_form.html', context)


@login_required
def member_delete(request, member_id):
    """Delete (deactivate) member"""
    member = get_object_or_404(Member, id=member_id)
    
    if request.method == 'POST':
        member.is_active = False
        member.save()
        messages.success(request, f'Member {member.full_name} has been deactivated.')
        return redirect('member_list')
    
    context = {'member': member}
    return render(request, 'gym_app/member_delete.html', context)


# ==================== TRAINER VIEWS ====================

@login_required
def trainer_list(request):
    """List all trainers"""
    trainers = Trainer.objects.filter(is_active=True)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        trainers = trainers.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(specialization__icontains=search_query)
        )
    
    # Filter by specialization
    specialization = request.GET.get('specialization')
    if specialization:
        trainers = trainers.filter(specialization=specialization)
    
    # Pagination
    paginator = Paginator(trainers, 10)
    page = request.GET.get('page')
    try:
        trainers = paginator.page(page)
    except PageNotAnInteger:
        trainers = paginator.page(1)
    except EmptyPage:
        trainers = paginator.page(paginator.num_pages)
    
    context = {
        'trainers': trainers,
        'search_query': search_query,
        'specialization': specialization,
    }
    return render(request, 'gym_app/trainer_list.html', context)


@login_required
def trainer_detail(request, trainer_id):
    """View trainer details"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    classes = GymClass.objects.filter(trainer=trainer, is_active=True)
    
    context = {
        'trainer': trainer,
        'classes': classes,
    }
    return render(request, 'gym_app/trainer_detail.html', context)


@login_required
def trainer_create(request):
    """Create new trainer"""
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        specialization = request.POST.get('specialization')
        experience_years = request.POST.get('experience_years')
        certifications = request.POST.get('certifications')
        bio = request.POST.get('bio')
        hourly_rate = request.POST.get('hourly_rate')
        hire_date = request.POST.get('hire_date')
        
        profile_image = request.FILES.get('profile_image')
        
        trainer = Trainer.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            profile_image=profile_image,
            specialization=specialization,
            experience_years=experience_years,
            certifications=certifications,
            bio=bio,
            hourly_rate=hourly_rate,
            hire_date=hire_date,
        )
        
        messages.success(request, f'Trainer {trainer.full_name} created successfully!')
        return redirect('trainer_detail', trainer_id=trainer.id)
    
    return render(request, 'gym_app/trainer_form.html', {'action': 'Create'})


@login_required
def trainer_update(request, trainer_id):
    """Update trainer"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    
    if request.method == 'POST':
        trainer.first_name = request.POST.get('first_name')
        trainer.last_name = request.POST.get('last_name')
        trainer.email = request.POST.get('email')
        trainer.phone = request.POST.get('phone')
        trainer.specialization = request.POST.get('specialization')
        trainer.experience_years = request.POST.get('experience_years')
        trainer.certifications = request.POST.get('certifications')
        trainer.bio = request.POST.get('bio')
        trainer.hourly_rate = request.POST.get('hourly_rate')
        trainer.hire_date = request.POST.get('hire_date')
        trainer.is_available = 'is_available' in request.POST
        
        if request.FILES.get('profile_image'):
            trainer.profile_image = request.FILES.get('profile_image')
        
        trainer.save()
        messages.success(request, f'Trainer {trainer.full_name} updated successfully!')
        return redirect('trainer_detail', trainer_id=trainer.id)
    
    context = {
        'trainer': trainer,
        'action': 'Update'
    }
    return render(request, 'gym_app/trainer_form.html', context)


@login_required
def trainer_delete(request, trainer_id):
    """Delete (deactivate) trainer"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    
    if request.method == 'POST':
        trainer.is_active = False
        trainer.save()
        messages.success(request, f'Trainer {trainer.full_name} has been deactivated.')
        return redirect('trainer_list')
    
    context = {'trainer': trainer}
    return render(request, 'gym_app/trainer_delete.html', context)


# ==================== CLASS VIEWS ====================

@login_required
def class_list(request):
    """List all classes"""
    classes = GymClass.objects.filter(is_active=True)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        classes = classes.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Filter by category
    category = request.GET.get('category')
    if category:
        classes = classes.filter(category=category)
    
    # Filter by day
    day = request.GET.get('day')
    if day:
        classes = classes.filter(day_of_week=day)
    
    # Pagination
    paginator = Paginator(classes, 10)
    page = request.GET.get('page')
    try:
        classes = paginator.page(page)
    except PageNotAnInteger:
        classes = paginator.page(1)
    except EmptyPage:
        classes = paginator.page(paginator.num_pages)
    
    context = {
        'classes': classes,
        'search_query': search_query,
        'category': category,
        'day': day,
    }
    return render(request, 'gym_app/class_list.html', context)


@login_required
def class_detail(request, class_id):
    """View class details"""
    gym_class = get_object_or_404(GymClass, id=class_id)
    enrollments = Enrollment.objects.filter(gym_class=gym_class, status='active')
    
    context = {
        'gym_class': gym_class,
        'enrollments': enrollments,
    }
    return render(request, 'gym_app/class_detail.html', context)


@login_required
def class_create(request):
    """Create new class"""
    trainers = Trainer.objects.filter(is_active=True, is_available=True)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        trainer_id = request.POST.get('trainer')
        category = request.POST.get('category')
        difficulty_level = request.POST.get('difficulty_level')
        day_of_week = request.POST.get('day_of_week')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        max_participants = request.POST.get('max_participants')
        
        image = request.FILES.get('image')
        
        trainer = Trainer.objects.get(id=trainer_id) if trainer_id else None
        
        gym_class = GymClass.objects.create(
            name=name,
            description=description,
            trainer=trainer,
            image=image,
            category=category,
            difficulty_level=difficulty_level,
            day_of_week=day_of_week,
            start_time=start_time,
            end_time=end_time,
            max_participants=max_participants,
        )
        
        messages.success(request, f'Class {gym_class.name} created successfully!')
        return redirect('class_detail', class_id=gym_class.id)
    
    context = {
        'action': 'Create',
        'trainers': trainers
    }
    return render(request, 'gym_app/class_form.html', context)


@login_required
def class_update(request, class_id):
    """Update class"""
    gym_class = get_object_or_404(GymClass, id=class_id)
    trainers = Trainer.objects.filter(is_active=True, is_available=True)
    
    if request.method == 'POST':
        gym_class.name = request.POST.get('name')
        gym_class.description = request.POST.get('description')
        trainer_id = request.POST.get('trainer')
        gym_class.trainer = Trainer.objects.get(id=trainer_id) if trainer_id else None
        gym_class.category = request.POST.get('category')
        gym_class.difficulty_level = request.POST.get('difficulty_level')
        gym_class.day_of_week = request.POST.get('day_of_week')
        gym_class.start_time = request.POST.get('start_time')
        gym_class.end_time = request.POST.get('end_time')
        gym_class.max_participants = request.POST.get('max_participants')
        
        if request.FILES.get('image'):
            gym_class.image = request.FILES.get('image')
        
        gym_class.save()
        messages.success(request, f'Class {gym_class.name} updated successfully!')
        return redirect('class_detail', class_id=gym_class.id)
    
    context = {
        'gym_class': gym_class,
        'action': 'Update',
        'trainers': trainers
    }
    return render(request, 'gym_app/class_form.html', context)


@login_required
def class_delete(request, class_id):
    """Delete (deactivate) class"""
    gym_class = get_object_or_404(GymClass, id=class_id)
    
    if request.method == 'POST':
        gym_class.is_active = False
        gym_class.save()
        messages.success(request, f'Class {gym_class.name} has been deactivated.')
        return redirect('class_list')
    
    context = {'gym_class': gym_class}
    return render(request, 'gym_app/class_delete.html', context)


# ==================== ENROLLMENT VIEWS ====================

@login_required
def enroll_in_class(request, class_id):
    """Enroll a member in a class"""
    gym_class = get_object_or_404(GymClass, id=class_id)
    
    if request.method == 'POST':
        member_id = request.POST.get('member')
        member = get_object_or_404(Member, id=member_id)
        
        # Check if already enrolled
        if Enrollment.objects.filter(member=member, gym_class=gym_class, status='active').exists():
            messages.error(request, f'{member.full_name} is already enrolled in this class.')
            return redirect('class_detail', class_id=class_id)
        
        # Check capacity
        if gym_class.current_participants >= gym_class.max_participants:
            messages.error(request, 'This class is full.')
            return redirect('class_detail', class_id=class_id)
        
        Enrollment.objects.create(member=member, gym_class=gym_class)
        gym_class.current_participants += 1
        gym_class.save()
        
        messages.success(request, f'{member.full_name} enrolled in {gym_class.name}!')
        return redirect('class_detail', class_id=class_id)
    
    members = Member.objects.filter(is_active=True)
    context = {
        'gym_class': gym_class,
        'members': members
    }
    return render(request, 'gym_app/enroll_member.html', context)


@login_required
def enrollment_list(request):
    """List all enrollments"""
    enrollments = Enrollment.objects.all()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        enrollments = enrollments.filter(status=status)
    
    # Filter by member
    member_id = request.GET.get('member')
    if member_id:
        enrollments = enrollments.filter(member_id=member_id)
    
    # Pagination
    paginator = Paginator(enrollments, 15)
    page = request.GET.get('page')
    try:
        enrollments = paginator.page(page)
    except PageNotAnInteger:
        enrollments = paginator.page(1)
    except EmptyPage:
        enrollments = paginator.page(paginator.num_pages)
    
    context = {
        'enrollments': enrollments,
        'status': status,
        'member_id': member_id,
    }
    return render(request, 'gym_app/enrollment_list.html', context)


@login_required
def cancel_enrollment(request, enrollment_id):
    """Cancel enrollment"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    class_id = enrollment.gym_class.id
    
    if request.method == 'POST':
        enrollment.status = 'cancelled'
        enrollment.save()
        
        gym_class = enrollment.gym_class
        gym_class.current_participants = max(0, gym_class.current_participants - 1)
        gym_class.save()
        
        messages.success(request, 'Enrollment cancelled successfully.')
        return redirect('class_detail', class_id=class_id)
    
    context = {'enrollment': enrollment}
    return render(request, 'gym_app/cancel_enrollment.html', context)


# ==================== ATTENDANCE VIEWS ====================

@login_required
def attendance_list(request):
    """List attendance records"""
    attendances = Attendance.objects.all()
    
    # Filter by date
    date = request.GET.get('date')
    if date:
        attendances = attendances.filter(date=date)
    
    # Filter by member
    member_id = request.GET.get('member')
    if member_id:
        attendances = attendances.filter(member_id=member_id)
    
    # Pagination
    paginator = Paginator(attendances, 20)
    page = request.GET.get('page')
    try:
        attendances = paginator.page(page)
    except PageNotAnInteger:
        attendances = paginator.page(1)
    except EmptyPage:
        attendances = paginator.page(paginator.num_pages)
    
    context = {
        'attendances': attendances,
        'date': date,
        'member_id': member_id,
    }
    return render(request, 'gym_app/attendance_list.html', context)


@login_required
def check_in(request):
    """Check in a member"""
    if request.method == 'POST':
        member_id = request.POST.get('member')
        member = get_object_or_404(Member, id=member_id)
        today = timezone.now().date()
        
        # Check if already checked in today
        if Attendance.objects.filter(member=member, date=today).exists():
            messages.info(request, f'{member.full_name} is already checked in today.')
            return redirect('attendance_list')
        
        Attendance.objects.create(member=member, date=today)
        messages.success(request, f'{member.full_name} checked in successfully!')
        return redirect('attendance_list')
    
    members = Member.objects.filter(is_active=True)
    context = {'members': members}
    return render(request, 'gym_app/check_in.html', context)


@login_required
def check_out(request, attendance_id):
    """Check out a member"""
    attendance = get_object_or_404(Attendance, id=attendance_id)
    
    if request.method == 'POST':
        attendance.check_out_time = timezone.now().time()
        attendance.save()
        messages.success(request, 'Check out successful!')
        return redirect('attendance_list')
    
    context = {'attendance': attendance}
    return render(request, 'gym_app/check_out.html', context)


# ==================== PAYMENT VIEWS ====================

@login_required
def payment_list(request):
    """List all payments"""
    payments = Payment.objects.all()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        payments = payments.filter(status=status)
    
    # Filter by member
    member_id = request.GET.get('member')
    if member_id:
        payments = payments.filter(member_id=member_id)
    
    # Filter by payment type
    payment_type = request.GET.get('payment_type')
    if payment_type:
        payments = payments.filter(payment_type=payment_type)
    
    # Calculate totals
    total_amount = sum(p.amount for p in payments.filter(status='completed'))
    
    # Pagination
    paginator = Paginator(payments, 15)
    page = request.GET.get('page')
    try:
        payments = paginator.page(page)
    except PageNotAnInteger:
        payments = paginator.page(1)
    except EmptyPage:
        payments = paginator.page(paginator.num_pages)
    
    context = {
        'payments': payments,
        'status': status,
        'member_id': member_id,
        'payment_type': payment_type,
        'total_amount': total_amount,
    }
    return render(request, 'gym_app/payment_list.html', context)


@login_required
def payment_create(request):
    """Create new payment"""
    members = Member.objects.filter(is_active=True)
    
    if request.method == 'POST':
        member_id = request.POST.get('member')
        member = get_object_or_404(Member, id=member_id)
        amount = request.POST.get('amount')
        payment_method = request.POST.get('payment_method')
        payment_type = request.POST.get('payment_type')
        transaction_id = request.POST.get('transaction_id')
        notes = request.POST.get('notes')
        
        Payment.objects.create(
            member=member,
            amount=amount,
            payment_method=payment_method,
            payment_type=payment_type,
            transaction_id=transaction_id,
            notes=notes,
        )
        
        messages.success(request, 'Payment recorded successfully!')
        return redirect('payment_list')
    
    context = {
        'members': members,
        'action': 'Create'
    }
    return render(request, 'gym_app/payment_form.html', context)


# ==================== DASHBOARD ====================

@login_required
def dashboard(request):
    """Admin dashboard"""
    total_members = Member.objects.filter(is_active=True).count()
    total_trainers = Trainer.objects.filter(is_active=True).count()
    total_classes = GymClass.objects.filter(is_active=True).count()
    total_enrollments = Enrollment.objects.filter(status='active').count()
    
    # Recent activities
    recent_members = Member.objects.filter(is_active=True).order_by('-created_at')[:5]
    recent_payments = Payment.objects.all()[:5]
    recent_attendances = Attendance.objects.order_by('-date', '-check_in_time')[:10]
    
    # Today's attendance
    today = timezone.now().date()
    today_attendances = Attendance.objects.filter(date=today).count()
    
    # This week's stats
    week_start = today - timedelta(days=today.weekday())
    week_attendances = Attendance.objects.filter(date__gte=week_start).count()
    
    # Monthly revenue
    month_start = today.replace(day=1)
    monthly_revenue = sum(
        p.amount for p in Payment.objects.filter(
            payment_date__gte=month_start,
            status='completed'
        )
    )
    
    context = {
        'total_members': total_members,
        'total_trainers': total_trainers,
        'total_classes': total_classes,
        'total_enrollments': total_enrollments,
        'recent_members': recent_members,
        'recent_payments': recent_payments,
        'recent_attendances': recent_attendances,
        'today_attendances': today_attendances,
        'week_attendances': week_attendances,
        'monthly_revenue': monthly_revenue,
    }
    return render(request, 'gym_app/dashboard.html', context)
