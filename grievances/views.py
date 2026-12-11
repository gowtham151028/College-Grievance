from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count
import json

from .models import User, Grievance, Category, ActionLog, Notification
from .forms import StudentRegisterForm, GrievanceSubmissionForm, AdminGrievanceUpdateForm
from .ai_service import analyze_and_process_grievance, predict_priority_from_text

def is_admin_user(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

def home_view(request):
    if request.user.is_authenticated:
        if is_admin_user(request.user):
            return redirect('admin_dashboard')
        return redirect('student_dashboard')
    return redirect('login')

def login_view(request):
    if request.user.is_authenticated:
        if is_admin_user(request.user):
            return redirect('admin_dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome, {user.get_full_name() or user.username}!")
            if is_admin_user(user):
                return redirect('admin_dashboard')
            return redirect('student_dashboard')
        else:
            # Check if user tried email instead of username
            username_input = request.POST.get('username', '').strip()
            password_input = request.POST.get('password', '')
            user_by_email = User.objects.filter(email=username_input).first()
            if user_by_email and user_by_email.check_password(password_input):
                login(request, user_by_email)
                messages.success(request, f"Welcome, {user_by_email.get_full_name() or user_by_email.username}!")
                if is_admin_user(user_by_email):
                    return redirect('admin_dashboard')
                return redirect('student_dashboard')
            messages.error(request, "Invalid username/email or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('student_dashboard')

    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Registration complete! Welcome {user.first_name}.")
            return redirect('student_dashboard')
        else:
            messages.error(request, "Please correct the highlighted errors.")
    else:
        form = StudentRegisterForm()

    return render(request, 'register.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out safely.")
    return redirect('login')

# ==================== STUDENT VIEWS ====================

@login_required
def student_dashboard(request):
    if is_admin_user(request.user) and not request.GET.get('view_as_student'):
        return redirect('admin_dashboard')

    grievances = Grievance.objects.filter(student=request.user).order_by('-created_at')
    
    total_count = grievances.count()
    pending_count = grievances.filter(status__in=['SUBMITTED', 'UNDER_REVIEW']).count()
    in_progress_count = grievances.filter(status='IN_PROGRESS').count()
    resolved_count = grievances.filter(status='RESOLVED').count()

    # Filter by category or status if provided
    selected_status = request.GET.get('status')
    if selected_status:
        grievances = grievances.filter(status=selected_status)

    context = {
        'grievances': grievances,
        'total_count': total_count,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'resolved_count': resolved_count,
        'selected_status': selected_status,
        'categories': Category.objects.all(),
    }
    return render(request, 'student_dashboard.html', context)

@login_required
def submit_grievance(request):
    if request.method == 'POST':
        form = GrievanceSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            grievance = form.save(commit=False)
            grievance.student = request.user
            grievance.status = 'SUBMITTED'
            grievance.save()

            # Execute AI Priority Analysis
            predicted_priority, confidence, reasoning = analyze_and_process_grievance(grievance)

            # Record initial log
            ActionLog.objects.create(
                grievance=grievance,
                user=request.user,
                action_type='SUBMITTED',
                new_status='SUBMITTED',
                notes="Grievance submitted by student."
            )

            # In-app notification for student
            Notification.objects.create(
                recipient=request.user,
                grievance=grievance,
                title=f"Grievance {grievance.complaint_id} Submitted",
                message=f"Your grievance '{grievance.title}' was submitted. AI classified priority as {predicted_priority}."
            )
            for administrator in User.objects.filter(is_staff=True):
                Notification.objects.create(
                    recipient=administrator,
                    grievance=grievance,
                    title="New grievance received",
                    message=f"{grievance.complaint_id} was submitted by {request.user.get_full_name() or request.user.username}.",
                )

            messages.success(request, f"Grievance {grievance.complaint_id} submitted! AI Predicted Priority: {predicted_priority}")
            return redirect('grievance_detail', grievance_id=grievance.id)
        else:
            messages.error(request, "Please verify all required form fields.")
    else:
        form = GrievanceSubmissionForm()

    return render(request, 'submit_grievance.html', {'form': form})

@login_required
def grievance_detail(request, grievance_id):
    grievance = get_object_or_404(Grievance, id=grievance_id)
    
    # Access check: students can only see their own grievances, admins can see all
    if not is_admin_user(request.user) and grievance.student != request.user:
        messages.error(request, "You do not have permission to view this grievance.")
        return redirect('student_dashboard')

    if request.method == 'POST' and 'add_note' in request.POST:
        note_text = request.POST.get('note', '').strip()
        if note_text:
            ActionLog.objects.create(
                grievance=grievance,
                user=request.user,
                action_type='NOTE_ADDED',
                notes=note_text
            )
            messages.success(request, "Your note has been added to the tracking log.")
            return redirect('grievance_detail', grievance_id=grievance.id)

    action_logs = grievance.action_logs.all().order_by('created_at')
    
    context = {
        'grievance': grievance,
        'action_logs': action_logs,
        'is_admin': is_admin_user(request.user),
    }
    return render(request, 'grievance_detail.html', context)

# ==================== ADMIN VIEWS ====================

@login_required
def admin_dashboard(request):
    if not is_admin_user(request.user):
        messages.error(request, "Access restricted to College Administrators.")
        return redirect('student_dashboard')

    all_grievances = Grievance.objects.all().select_related('student', 'category', 'resolved_by', 'assigned_to')

    # Metrics
    total_count = all_grievances.count()
    submitted_count = all_grievances.filter(status='SUBMITTED').count()
    under_review_count = all_grievances.filter(status='UNDER_REVIEW').count()
    pending_count = submitted_count + under_review_count
    in_progress_count = all_grievances.filter(status='IN_PROGRESS').count()
    resolved_count = all_grievances.filter(status='RESOLVED').count()
    high_priority_count = all_grievances.filter(priority='HIGH').count()
    emergency_count = all_grievances.filter(priority='EMERGENCY').count()

    # Filtering & Search
    search_query = request.GET.get('q', '').strip()
    filter_category = request.GET.get('category', '')
    filter_priority = request.GET.get('priority', '')
    filter_status = request.GET.get('status', '')
    filter_date_from = request.GET.get('date_from', '')
    filter_date_to = request.GET.get('date_to', '')

    filtered_grievances = all_grievances

    if search_query:
        filtered_grievances = filtered_grievances.filter(
            Q(complaint_id__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(student__username__icontains=search_query) |
            Q(student__first_name__icontains=search_query) |
            Q(student__last_name__icontains=search_query)
        )

    if filter_category:
        filtered_grievances = filtered_grievances.filter(category__id=filter_category)

    if filter_priority:
        filtered_grievances = filtered_grievances.filter(priority=filter_priority)

    if filter_status:
        filtered_grievances = filtered_grievances.filter(status=filter_status)

    if filter_date_from:
        filtered_grievances = filtered_grievances.filter(created_at__date__gte=filter_date_from)

    if filter_date_to:
        filtered_grievances = filtered_grievances.filter(created_at__date__lte=filter_date_to)

    context = {
        'grievances': filtered_grievances,
        'categories': Category.objects.all(),
        'total_count': total_count,
        'submitted_count': submitted_count,
        'under_review_count': under_review_count,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'resolved_count': resolved_count,
        'high_priority_count': high_priority_count,
        'emergency_count': emergency_count,
        'search_query': search_query,
        'filter_category': filter_category,
        'filter_priority': filter_priority,
        'filter_status': filter_status,
        'filter_date_from': filter_date_from,
        'filter_date_to': filter_date_to,
        'admin_users': User.objects.filter(is_staff=True).order_by('first_name', 'last_name', 'username'),
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
def admin_update_grievance(request, grievance_id):
    """Show and save the complete admin grievance management workflow."""
    if not is_admin_user(request.user):
        messages.error(request, "Access restricted to College Administrators.")
        return redirect('student_dashboard')

    grievance = get_object_or_404(
        Grievance.objects.select_related('student', 'category', 'resolved_by', 'assigned_to'),
        id=grievance_id,
    )

    if request.method == 'POST':
        form = AdminGrievanceUpdateForm(request.POST, request.FILES, instance=grievance)
        if not form.is_valid():
            messages.error(request, "Please correct the highlighted admin update fields.")
            context = {
                'grievance': grievance,
                'form': form,
                'action_logs': grievance.action_logs.select_related('user').all(),
            }
            return render(request, 'admin_grievance_update.html', context)

        resolving = form.cleaned_data['status'] == 'RESOLVED' or request.POST.get('resolve') == '1'
        resolution_proof = form.cleaned_data.get('resolution_proof')
        action_taken = form.cleaned_data.get('action_taken', '').strip()
        if resolving and not resolution_proof and not grievance.resolution_proof:
            messages.error(request, "Please upload a resolution proof image before marking this grievance as resolved.")
            return redirect('update_grievance', grievance_id=grievance.id)
        if resolving and not action_taken:
            messages.error(request, "Please enter the action taken before marking this grievance as resolved.")
            return redirect('update_grievance', grievance_id=grievance.id)

        old_status = grievance.status
        grievance = form.save(commit=False)
        if resolving:
            grievance.resolution_date = form.cleaned_data.get('resolution_date') or grievance.resolution_date or timezone.now()
            grievance.resolved_by = request.user
        elif old_status == 'RESOLVED' and grievance.status != 'RESOLVED':
            grievance.resolution_date = None
            grievance.resolved_by = None
        grievance.save()

        changed_details = []
        if old_status != grievance.status:
            changed_details.append(f"Status: {old_status} -> {grievance.status}")
        if action_taken:
            changed_details.append(f"Action taken: {action_taken}")
        if grievance.admin_response:
            changed_details.append(f"Admin response: {grievance.admin_response}")
        if grievance.assigned_department or grievance.assigned_to:
            assigned_name = grievance.assigned_to.get_full_name() if grievance.assigned_to else 'Unassigned'
            changed_details.append(f"Assignment: {grievance.assigned_department or 'No department'} / {assigned_name}")
        ActionLog.objects.create(
            grievance=grievance,
            user=request.user,
            action_type='RESOLVED' if resolving else 'ADMIN_UPDATE',
            old_status=old_status,
            new_status=grievance.status,
            notes='; '.join(changed_details) or f"Updated {grievance.complaint_id}.",
        )
        if resolution_proof:
            ActionLog.objects.create(
                grievance=grievance,
                user=request.user,
                action_type='RESOLUTION_PROOF_UPLOADED',
                old_status=old_status,
                new_status=grievance.status,
                notes=f"Resolution proof uploaded: {grievance.resolution_proof.name}",
            )
        Notification.objects.create(
            recipient=grievance.student,
            grievance=grievance,
            title=f"Status Update: {grievance.complaint_id}",
            message=(
                f"Your grievance {grievance.complaint_id} has been resolved."
                if resolving else f"Your grievance {grievance.complaint_id} is now '{grievance.get_status_display()}'."
            ),
        )
        messages.success(request, f"Updated {grievance.complaint_id} successfully.")
        return redirect('update_grievance', grievance_id=grievance.id)

    context = {
        'grievance': grievance,
        'form': AdminGrievanceUpdateForm(instance=grievance),
        'action_logs': grievance.action_logs.select_related('user').all(),
    }
    return render(request, 'admin_grievance_update.html', context)

# ==================== AJAX / API ENDPOINTS ====================

def api_predict_priority(request):
    """Live interactive AI prediction endpoint for the grievance form"""
    text = request.GET.get('text', '') or request.POST.get('text', '')
    if not text:
        try:
            body = json.loads(request.body.decode('utf-8'))
            text = body.get('text', '')
        except Exception:
            text = ''

    priority, confidence, reasoning = predict_priority_from_text(text)
    return JsonResponse({
        'priority': priority,
        'confidence': round(confidence, 2),
        'reasoning': reasoning
    })

@login_required
def api_notifications(request):
    """Returns in-app notifications for current user"""
    notifications = Notification.objects.filter(recipient=request.user)[:10]
    unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()

    data = [
        {
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'is_read': n.is_read,
            'created_at': n.created_at.strftime('%b %d, %H:%M'),
            'grievance_id': n.grievance.id,
            'complaint_id': n.grievance.complaint_id,
        }
        for n in notifications
    ]
    return JsonResponse({'unread_count': unread_count, 'notifications': data})

@login_required
def api_mark_notifications_read(request):
    """Marks all notifications as read"""
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'success': True})
