import os
import django
from PIL import Image, ImageDraw, ImageFont

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_grievance.settings')
django.setup()

from django.core.files.base import ContentFile
from django.utils import timezone
from grievances.models import User, Category, Grievance, ActionLog, Notification
import io

def generate_sample_image(title, subtitle, bg_color=(42, 82, 152), text_color=(255, 255, 255), is_resolution=False):
    width, height = 640, 400
    img = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Draw border
    border_color = (46, 204, 113) if is_resolution else (241, 196, 15)
    draw.rectangle([(10, 10), (width - 10, height - 10)], outline=border_color, width=4)

    # Header badge
    badge_bg = (46, 204, 113) if is_resolution else (231, 76, 60)
    draw.rectangle([(20, 20), (width - 20, 70)], fill=badge_bg)
    header_text = "COLLEGE MAINTENANCE - RESOLUTION PROOF" if is_resolution else "STUDENT ATTACHED EVIDENCE"
    draw.text((30, 35), header_text, fill=(255, 255, 255))

    # Main text
    draw.text((40, 120), title, fill=text_color)
    draw.text((40, 170), subtitle, fill=(200, 220, 240))

    # Timestamp & watermark
    timestamp = timezone.now().strftime("%d-%b-%Y %I:%M %p")
    draw.text((40, 320), f"Captured: {timestamp}", fill=(180, 200, 220))
    status_tag = "[STATUS: RESOLVED & VERIFIED]" if is_resolution else "[STATUS: VERIFICATION PENDING]"
    draw.text((40, 350), status_tag, fill=border_color)

    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=90)
    return ContentFile(buffer.getvalue())

def seed():
    print("--- 1. Seeding Categories ---")
    category_names = [
        ("Classroom", "fa-chalkboard-user"),
        ("Electrical", "fa-bolt"),
        ("Water & Sanitation", "fa-faucet-drip"),
        ("Hostel", "fa-hotel"),
        ("Food/Canteen", "fa-utensils"),
        ("Transport", "fa-bus"),
        ("Laboratory", "fa-flask-vial"),
        ("Library", "fa-book"),
        ("Internet/Wi-Fi", "fa-wifi"),
        ("Campus Cleanliness", "fa-broom"),
        ("Security", "fa-shield-halved"),
        ("Academic", "fa-graduation-cap"),
        ("Other", "fa-circle-question"),
    ]
    categories = {}
    for name, icon in category_names:
        cat, _ = Category.objects.get_or_create(name=name, defaults={'icon': icon, 'description': f"Issues relating to {name}"})
        categories[name] = cat
    print(f"Created {len(categories)} categories.")

    print("\n--- 2. Seeding Demo Users ---")
    # Admin Demo Account
    admin, _ = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@college.com',
            'first_name': 'Chief',
            'last_name': 'Administrator',
            'role': 'ADMIN',
            'is_staff': True,
            'is_superuser': True
        }
    )
    admin.email = 'admin@college.com'
    admin.set_password('admin123')
    admin.is_staff = True
    admin.role = 'ADMIN'
    admin.save()
    print("Admin created: admin@college.com / admin123")

    # Student Demo Account
    student, _ = User.objects.get_or_create(
        username='student',
        defaults={
            'email': 'student@college.com',
            'first_name': 'Alex',
            'last_name': 'Johnson',
            'role': 'STUDENT',
            'phone_number': '+91 98765 43210'
        }
    )
    student.email = 'student@college.com'
    student.set_password('student123')
    student.save()
    print("Student created: student@college.com / student123")

    # Secondary Student
    student2, _ = User.objects.get_or_create(
        username='priya_s',
        defaults={
            'email': 'priya@college.com',
            'first_name': 'Priya',
            'last_name': 'Sharma',
            'role': 'STUDENT',
            'phone_number': '+91 98765 12345'
        }
    )
    student2.set_password('student123')
    student2.save()

    print("\n--- 3. Seeding Realistic Grievances ---")
    # GRV-1001: Classroom Fan Not Working (Electrical, Medium, In Progress)
    g1, _ = Grievance.objects.get_or_create(
        id=1,
        defaults={
            'student': student,
            'category': categories["Electrical"],
            'title': "Classroom Fan Not Working",
            'description': "In Room 302, the middle ceiling fan regulator sparked and the fan has completely stopped rotating. Room gets extremely warm during afternoon lectures.",
            'location': "Main Academic Block, 3rd Floor, Room 302",
            'status': "IN_PROGRESS",
            'priority': "MEDIUM",
            'ai_predicted_priority': "MEDIUM",
            'ai_confidence': 0.85,
            'ai_reasoning': "Inconvenience keywords identified: 'fan not working', 'stopped rotating'. No open electrical flame reported. Assigned Medium priority.",
            'admin_response': "Assigned to Campus Electrical Team. Replacement capacitor and motor requisitioned."
        }
    )
    g1.complaint_id = "GRV-1001"
    img1 = generate_sample_image("EVIDENCE: Broken Ceiling Fan", "Location: Room 302, Main Academic Block", bg_color=(52, 73, 94))
    g1.student_image.save("fan_broken.jpg", img1, save=False)
    g1.save()

    ActionLog.objects.get_or_create(
        grievance=g1, action_type='SUBMITTED',
        defaults={'user': student, 'new_status': 'SUBMITTED', 'notes': 'Grievance submitted by student.'}
    )
    ActionLog.objects.get_or_create(
        grievance=g1, action_type='STATUS_UPDATE',
        defaults={'user': admin, 'old_status': 'SUBMITTED', 'new_status': 'IN_PROGRESS', 'notes': 'Campus Electrical Team dispatched for inspection.'}
    )

    # GRV-1002: Drinking Water Problem (Water & Sanitation, High, Submitted)
    g2, _ = Grievance.objects.get_or_create(
        id=2,
        defaults={
            'student': student2,
            'category': categories["Water & Sanitation"],
            'title': "Drinking Water Problem",
            'description': "The RO drinking water cooler near the Science Block Ground Floor is completely empty and dispensing murky brown water. No drinking water available for 300+ students.",
            'location': "Science Block, Ground Floor Water Station",
            'status': "SUBMITTED",
            'priority': "HIGH",
            'ai_predicted_priority': "HIGH",
            'ai_confidence': 0.90,
            'ai_reasoning': "High-impact keywords: 'drinking water', 'no drinking water available'. Critical student health and hydration necessity. AI suggested High priority."
        }
    )
    g2.complaint_id = "GRV-1002"
    img2 = generate_sample_image("EVIDENCE: Water Dispenser Issue", "Location: Science Block Ground Floor", bg_color=(41, 128, 185))
    g2.student_image.save("water_issue.jpg", img2, save=False)
    g2.save()

    ActionLog.objects.get_or_create(
        grievance=g2, action_type='SUBMITTED',
        defaults={'user': student2, 'new_status': 'SUBMITTED', 'notes': 'Grievance submitted by student.'}
    )

    # GRV-1003: Hostel Bathroom Maintenance (Hostel, Medium, Resolved)
    g3, _ = Grievance.objects.get_or_create(
        id=3,
        defaults={
            'student': student,
            'category': categories["Hostel"],
            'title': "Hostel Bathroom Maintenance",
            'description': "Continuous water leakage from shower valve in Hostel Block C, 2nd floor common washroom. Water accumulates on floor creating slippery hazard.",
            'location': "Hostel Block C, 2nd Floor Common Washroom",
            'status': "RESOLVED",
            'priority': "MEDIUM",
            'ai_predicted_priority': "MEDIUM",
            'ai_confidence': 0.78,
            'ai_reasoning': "Keywords 'leakage', 'washroom'. Inconvenience with slipping hazard. Marked Medium priority.",
            'admin_response': "Plumbing maintenance team replaced valve and washer.",
            'action_taken': "Plumbing crew attended the site at 11:30 AM. Replaced defective ceramic disc cartridge and high-pressure flexi hose. Floor drain unblocked and sanitized. Area inspected and fully functional.",
            'resolution_date': timezone.now() - timezone.timedelta(hours=4),
            'resolved_by': admin
        }
    )
    g3.complaint_id = "GRV-1003"
    img3_prob = generate_sample_image("EVIDENCE: Leaking Washroom Valve", "Hostel Block C, 2nd Floor", bg_color=(108, 92, 231))
    g3.student_image.save("hostel_leak.jpg", img3_prob, save=False)
    img3_res = generate_sample_image("RESOLUTION PROOF: Valve Replaced", "Tested & Approved by Hostel Supervisor", bg_color=(39, 174, 96), is_resolution=True)
    g3.resolution_proof.save("hostel_resolved_proof.jpg", img3_res, save=False)
    g3.save()

    ActionLog.objects.get_or_create(
        grievance=g3, action_type='SUBMITTED',
        defaults={'user': student, 'new_status': 'SUBMITTED', 'notes': 'Grievance submitted by student.'}
    )
    ActionLog.objects.get_or_create(
        grievance=g3, action_type='RESOLVED',
        defaults={'user': admin, 'old_status': 'IN_PROGRESS', 'new_status': 'RESOLVED', 'notes': 'Problem resolved. New valve installed and tested.'}
    )

    # GRV-1004: Sparks from Main Switchboard in Physics Lab (Laboratory, Emergency, Under Review)
    g4, _ = Grievance.objects.get_or_create(
        id=4,
        defaults={
            'student': student2,
            'category': categories["Laboratory"],
            'title': "Sparks from Main Switchboard in Physics Lab",
            'description': "Sparks and continuous buzzing sound coming from main circuit breaker board inside Optics Darkroom during lab hours. High risk of electrical shock or fire hazard!",
            'location': "Physics Department, 1st Floor, Optics Lab",
            'status': "UNDER_REVIEW",
            'priority': "EMERGENCY",
            'ai_predicted_priority': "EMERGENCY",
            'ai_confidence': 0.98,
            'ai_reasoning': "Emergency keywords detected: 'sparks', 'fire hazard', 'electrical shock'. Immediate physical danger to students. Escalated to Emergency Priority.",
            'admin_response': "Lab evacuated temporarily. Chief Campus Electrical Engineer notified urgently."
        }
    )
    g4.complaint_id = "GRV-1004"
    img4 = generate_sample_image("EMERGENCY EVIDENCE: Lab Switchboard Sparks", "Physics Optics Lab, 1st Floor", bg_color=(192, 57, 43))
    g4.student_image.save("switchboard_sparks.jpg", img4, save=False)
    g4.save()

    ActionLog.objects.get_or_create(
        grievance=g4, action_type='SUBMITTED',
        defaults={'user': student2, 'new_status': 'SUBMITTED', 'notes': 'Grievance submitted by student.'}
    )
    ActionLog.objects.get_or_create(
        grievance=g4, action_type='STATUS_UPDATE',
        defaults={'user': admin, 'old_status': 'SUBMITTED', 'new_status': 'UNDER_REVIEW', 'notes': 'Emergency review triggered. Chief engineer summoned.'}
    )

    # GRV-1005: Library Wi-Fi disconnected on 2nd floor (Internet/Wi-Fi, Low, Submitted)
    g5, _ = Grievance.objects.get_or_create(
        id=5,
        defaults={
            'student': student,
            'category': categories["Internet/Wi-Fi"],
            'title': "Library Wi-Fi Disconnected on 2nd Floor",
            'description': "Wi-Fi access point 'Campus-Student-5G' on Central Library 2nd floor study cubicles has been dropping connection every 5 minutes.",
            'location': "Central Library, 2nd Floor Reference Section",
            'status': "SUBMITTED",
            'priority': "LOW",
            'ai_predicted_priority': "LOW",
            'ai_confidence': 0.72,
            'ai_reasoning': "Keywords: 'wifi issue', 'slow connection'. Inconvenience with alternate study areas available. Assigned Low priority."
        }
    )
    g5.complaint_id = "GRV-1005"
    img5 = generate_sample_image("EVIDENCE: Router Disconnection", "Central Library, 2nd Floor", bg_color=(22, 160, 133))
    g5.student_image.save("wifi_issue.jpg", img5, save=False)
    g5.save()

    ActionLog.objects.get_or_create(
        grievance=g5, action_type='SUBMITTED',
        defaults={'user': student, 'new_status': 'SUBMITTED', 'notes': 'Grievance submitted by student.'}
    )

    # Notifications
    Notification.objects.get_or_create(
        recipient=student,
        grievance=g3,
        defaults={
            'title': "Grievance GRV-1003 Resolved",
            'message': "🔔 Your grievance GRV-1003 has been resolved by the administration. You can view the resolution proof in your portal.",
            'is_read': False
        }
    )
    Notification.objects.get_or_create(
        recipient=student,
        grievance=g1,
        defaults={
            'title': "Status Update: GRV-1001",
            'message': "Your grievance GRV-1001 is now 'In Progress'. Campus Electrical Team is attending.",
            'is_read': True
        }
    )
    Notification.objects.get_or_create(
        recipient=student2,
        grievance=g4,
        defaults={
            'title': "Emergency Alert: GRV-1004 Under Review",
            'message': "Your grievance GRV-1004 has been escalated as EMERGENCY. Chief Engineer dispatched.",
            'is_read': False
        }
    )

    print("\n--- Seed Data Generation Complete! ---")
    print("5 Realistic Grievances seeded across all priority levels & statuses.")
    print("GRV-1003 has full resolution proof image attached.")

if __name__ == '__main__':
    seed()
