from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Member(models.Model):
    """Member model for gym members"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ])
    profile_image = models.ImageField(upload_to='members/', default='default-member.png', blank=True)
    membership_type = models.CharField(max_length=50, choices=[
        ('basic', 'Basic'),
        ('standard', 'Standard'),
        ('premium', 'Premium'),
        ('vip', 'VIP')
    ])
    membership_start = models.DateField(null=True, blank=True)
    membership_end = models.DateField(null=True, blank=True)
    emergency_contact = models.CharField(max_length=100, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def is_membership_valid(self):
        if self.membership_end:
            return self.membership_end >= timezone.now().date()
        return False


class Trainer(models.Model):
    """Trainer model for gym trainers"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    profile_image = models.ImageField(upload_to='trainers/', default='default-trainer.png', blank=True)
    specialization = models.CharField(max_length=100)
    experience_years = models.IntegerField(default=0)
    certifications = models.TextField(blank=True)
    bio = models.TextField(blank=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_available = models.BooleanField(default=True)
    hire_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.specialization}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class GymClass(models.Model):
    """Fitness class model"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    trainer = models.ForeignKey(Trainer, on_delete=models.SET_NULL, null=True, blank=True, related_name='classes')
    image = models.ImageField(upload_to='classes/', default='default-class.png', blank=True)
    category = models.CharField(max_length=50, choices=[
        ('yoga', 'Yoga'),
        ('cardio', 'Cardio'),
        ('strength', 'Strength'),
        ('hiit', 'HIIT'),
        ('spinning', 'Spinning'),
        ('zumba', 'Zumba'),
        ('pilates', 'Pilates'),
        ('boxing', 'Boxing'),
        ('crossfit', 'CrossFit'),
        ('other', 'Other')
    ])
    difficulty_level = models.CharField(max_length=20, choices=[
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('all', 'All Levels')
    ])
    day_of_week = models.CharField(max_length=20, choices=[
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday')
    ])
    start_time = models.TimeField()
    end_time = models.TimeField()
    max_participants = models.IntegerField(default=20)
    current_participants = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.name} - {self.day_of_week} at {self.start_time}"


class Enrollment(models.Model):
    """Member enrollment in classes"""
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='enrollments')
    gym_class = models.ForeignKey(GymClass, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='active')

    class Meta:
        unique_together = ['member', 'gym_class']
        ordering = ['-enrollment_date']

    def __str__(self):
        return f"{self.member.full_name} - {self.gym_class.name}"


class Attendance(models.Model):
    """Track member attendance"""
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    check_in_time = models.TimeField(auto_now_add=True)
    check_out_time = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date', '-check_in_time']
        unique_together = ['member', 'date']

    def __str__(self):
        return f"{self.member.full_name} - {self.date}"


class Payment(models.Model):
    """Payment tracking for memberships"""
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, choices=[
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('online', 'Online Transfer'),
        ('other', 'Other')
    ])
    payment_type = models.CharField(max_length=50, choices=[
        ('membership', 'Membership'),
        ('personal_training', 'Personal Training'),
        ('class_enrollment', 'Class Enrollment'),
        ('other', 'Other')
    ])
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded')
    ], default='completed')
    transaction_id = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f"{self.member.full_name} - ${self.amount} - {self.payment_date}"


class Announcement(models.Model):
    """Gym announcements"""
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='announcements/', blank=True)
    is_active = models.BooleanField(default=True)
    publish_date = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-publish_date']

    def __str__(self):
        return self.title


class Contact(models.Model):
    """Contact form submissions"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"
