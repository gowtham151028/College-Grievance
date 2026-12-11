import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_grievance.settings')
django.setup()

from grievances.models import User, Category, Grievance, AIAnalysis, ActionLog
from django.utils import timezone

def populate():
    print("--- Creating Categories ---")
    categories_data = [
        ("Hostel Facilities", "Issues regarding room maintenance, water, cleanliness, and electricity in hostels"),
        ("Transport / Bus", "College bus timing, route delays, bus condition and bus pass issues"),
        ("Computer Labs & IT", "System malfunction, internet connectivity, software installation and lab equipment"),
        ("Classroom & Infrastructure", "Projector, fans, benches, lighting and air conditioning issues"),
        ("Food & Canteen", "Food quality, hygiene, pricing and drinking water availability"),
        ("Library Services", "Book availability, digital library access, library environment"),
    ]
    categories = {}
    for name, desc in categories_data:
        cat, created = Category.objects.get_or_create(name=name, defaults={'description': desc})
        categories[name] = cat
        print(f" Category: {cat.name} ({'Created' if created else 'Already exists'})")

    print("\n--- Creating Users ---")
    # Students
    student1, _ = User.objects.get_or_create(
        username='student_arun',
        defaults={'first_name': 'Arun', 'last_name': 'Kumar', 'email': 'arun@college.edu', 'role': 'STUDENT'}
    )
    student1.set_password('student123')
    student1.save()

    student2, _ = User.objects.get_or_create(
        username='student_priya',
        defaults={'first_name': 'Priya', 'last_name': 'Dharshini', 'email': 'priya@college.edu', 'role': 'STUDENT'}
    )
    student2.set_password('student123')
    student2.save()

    # Department Staff
    hostel_staff, _ = User.objects.get_or_create(
        username='warden_hostel',
        defaults={'first_name': 'Ramesh', 'last_name': 'Hostel Warden', 'email': 'warden@college.edu', 'role': 'DEPARTMENT_STAFF', 'department_name': 'Hostel Maintenance'}
    )
    hostel_staff.set_password('staff123')
    hostel_staff.is_staff = True
    hostel_staff.save()

    lab_staff, _ = User.objects.get_or_create(
        username='admin_itlab',
        defaults={'first_name': 'Suresh', 'last_name': 'IT Incharge', 'email': 'itadmin@college.edu', 'role': 'DEPARTMENT_STAFF', 'department_name': 'IT & Computer Labs'}
    )
    lab_staff.set_password('staff123')
    lab_staff.is_staff = True
    lab_staff.save()

    print(" Users ready: student_arun, student_priya, warden_hostel, admin_itlab")

    print("\n--- Creating Grievances & Simulating AI Analysis ---")

    # 1. P1 - Critical Grievance (Full workflow: Submitted -> Assigned -> In Progress -> Resolved)
    g1, created = Grievance.objects.get_or_create(
        title="Severe electrical spark and water leakage near switchboard in Hostel Block B",
        student=student1,
        defaults={
            'category': categories["Hostel Facilities"],
            'description': "Water is leaking from the ceiling directly onto the main power switchboard in Room 204, Block B. We saw smoke and sparks. This is a severe fire hazard for the entire floor!",
            'status': 'RESOLVED',
            'priority': 'P1_CRITICAL',
            'assigned_department': hostel_staff
        }
    )
    if created or not hasattr(g1, 'ai_analysis'):
        AIAnalysis.objects.update_or_create(
            grievance=g1,
            defaults={
                'predicted_category': 'Hostel Facilities',
                'severity_score': 0.96,
                'similarity_score': 0.05,
                'explanation': "High danger keywords detected: 'electrical spark', 'smoke', 'fire hazard', 'water leakage'. Risk factor assessed as critical emergency. Immediate human intervention advised."
            }
        )
        # Action Logs showing complete lifecycle resolution
        ActionLog.objects.create(
            grievance=g1,
            user=student1,
            action_type='STATUS_CHANGED',
            remark="Grievance submitted by student."
        )
        ActionLog.objects.create(
            grievance=g1,
            user=None,
            action_type='AI_ANALYZED',
            remark="AI auto-classified as 'Hostel Facilities', Severity Score: 0.96 (P1 - Critical). Auto-routed to Hostel Maintenance."
        )
        ActionLog.objects.create(
            grievance=g1,
            user=hostel_staff,
            action_type='STATUS_CHANGED',
            remark="Status changed to IN_PROGRESS: Electrician and maintenance team dispatched immediately. Main breaker temporarily shut down."
        )
        ActionLog.objects.create(
            grievance=g1,
            user=hostel_staff,
            action_type='REMARK_ADDED',
            remark="Roof plumbing joint repaired. Damaged switchboard replaced with waterproof enclosure. Tested and power restored safely."
        )
        ActionLog.objects.create(
            grievance=g1,
            user=hostel_staff,
            action_type='STATUS_CHANGED',
            remark="Status changed to RESOLVED: Problem completely rectified and inspected by chief engineer."
        )
    print(" [1] Created Grievance 1 (P1 - Critical): Fully Resolved lifecycle demonstrated.")

    # 2. P2 - High Grievance (In Progress)
    g2, created = Grievance.objects.get_or_create(
        title="Projector and 12 computers not booting before semester practical exams in Lab 3",
        student=student2,
        defaults={
            'category': categories["Computer Labs & IT"],
            'description': "In Lab 3, Row 2 and 3 systems have OS boot failure errors. Practical exams start day after tomorrow and students cannot practice.",
            'status': 'IN_PROGRESS',
            'priority': 'P2_HIGH',
            'assigned_department': lab_staff
        }
    )
    if created or not hasattr(g2, 'ai_analysis'):
        AIAnalysis.objects.update_or_create(
            grievance=g2,
            defaults={
                'predicted_category': 'Computer Labs & IT',
                'severity_score': 0.78,
                'similarity_score': 0.12,
                'explanation': "High impact: 'semester practical exams', '12 computers not booting'. Priority marked as P2 High due to upcoming deadline."
            }
        )
        ActionLog.objects.create(
            grievance=g2,
            user=student2,
            action_type='STATUS_CHANGED',
            remark="Grievance submitted by student."
        )
        ActionLog.objects.create(
            grievance=g2,
            user=lab_staff,
            action_type='STATUS_CHANGED',
            remark="Status changed to IN_PROGRESS: Network boot image re-deployed on affected systems."
        )
    print(" [2] Created Grievance 2 (P2 - High): In Progress.")

    # 3. P3 - Medium Grievance (Pending)
    g3, created = Grievance.objects.get_or_create(
        title="College Bus Route 14 arriving 25 minutes late consistently this week",
        student=student1,
        defaults={
            'category': categories["Transport / Bus"],
            'description': "Bus Route No 14 arrives after 8:40 AM at Tambaram stop, causing students to miss the first period attendance.",
            'status': 'PENDING',
            'priority': 'P3_MEDIUM'
        }
    )
    if created or not hasattr(g3, 'ai_analysis'):
        AIAnalysis.objects.update_or_create(
            grievance=g3,
            defaults={
                'predicted_category': 'Transport / Bus',
                'severity_score': 0.52,
                'similarity_score': 0.88,
                'duplicate_of': None,
                'explanation': "Medium impact: Frequent transit delay impacting morning attendance. Similar complaint detected from Route 14 students."
            }
        )
        ActionLog.objects.create(
            grievance=g3,
            user=student1,
            action_type='STATUS_CHANGED',
            remark="Grievance submitted by student. Awaiting admin review."
        )
    print(" [3] Created Grievance 3 (P3 - Medium): Pending.")

    # 4. Duplicate Grievance Example (Testing Similar Complaint Detection)
    g4, created = Grievance.objects.get_or_create(
        title="Bus No 14 is late every morning at Tambaram",
        student=student2,
        defaults={
            'category': categories["Transport / Bus"],
            'description': "Bus 14 delay problem. We are reaching late to college every day.",
            'status': 'PENDING',
            'priority': 'P3_MEDIUM'
        }
    )
    if created or not hasattr(g4, 'ai_analysis'):
        AIAnalysis.objects.update_or_create(
            grievance=g4,
            defaults={
                'predicted_category': 'Transport / Bus',
                'severity_score': 0.50,
                'similarity_score': 0.92,
                'duplicate_of': g3,
                'explanation': "High similarity (92%) detected with Grievance #" + str(g3.id) + " ('Bus Route 14 arriving 25 minutes late'). Grouped together for administrative action."
            }
        )
        ActionLog.objects.create(
            grievance=g4,
            user=student2,
            action_type='AI_ANALYZED',
            remark=f"Flagged as duplicate of Grievance ID #{g3.id}. Grouped under same transport issue."
        )
    print(" [4] Created Grievance 4 (Duplicate Example): Grouped with Grievance 3.")

    print("\n--- Done Populating Sample Data! ---")

if __name__ == '__main__':
    populate()
