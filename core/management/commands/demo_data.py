from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from bookings.models import Booking
from chatbox.models import Conversation, Message
from gigs.models import Gig
from notifications_app.models import Notification
from portfolios.models import FreelancerProfile
from reviews.models import Review


class Command(BaseCommand):
    help = "Create demo users, profiles, gigs, chat, bookings, notifications, and reviews."

    RAW_GITHUB_SCREENSHOT_BASE = "https://raw.githubusercontent.com/jamalihassan0307/jamalihassan0307/main/"

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        main_user = self._upsert_user(
            User,
            username="jamalhassan0307",
            email="alihassanjamtmp@gmail.com",
            password="user12345",
            role=User.ROLE_FREELANCER,
            phone_number="03073921189",
            first_name="Ali",
            last_name="Hassan",
            is_verified=True,
        )

        self._upsert_profile(
            main_user,
            full_name="Ali Hassan",
            headline="Flutter Developer | Cross-Platform Apps | Package Creator | Open Source Contributor",
            bio=(
                "Experienced Flutter Developer with 2+ years building high performance mobile applications and reusable "
                "packages. Passionate about elegant solutions, clean architecture, and innovative UI. "
                "Available for full-time and contract roles (Remote/On-site Bahawalpur)."
            ),
            location="Lahore, Punjab, Pakistan",
            website_url="https://jamalihassan.me/",
            github_url="https://github.com/jamalihassan0307",
            linkedin_url="https://www.linkedin.com/in/jamalihassan0307",
            education=(
                "The Islamia University of Bahawalpur - BS Computer Science (Apr 2022 - Apr 2026)\n"
                "Khawaja Fareed College - FSC ICS (Jun 2020 - Jun 2022)"
            ),
            experience=(
                "Freelancing (Jan 2025 - Present): 8+ Flutter apps, package development, Gemini AI integration, CI/CD.\n"
                "FA Professional Freedom (Sep 2024 - Jan 2025): Senior App Frontend-Backend Developer, 5+ production apps, "
                "Firebase multi-role systems, performance optimization.\n"
                "ASP.NET + Flutter Internship (Jul 2024 - Aug 2024): REST APIs, JWT auth, Flutter integration.\n"
                "Remote Flutter Developer (Feb 2024 - Jul 2024): International projects, app size optimization, Stripe integration.\n"
                "7 Skies Solution (Jun 2023 - Feb 2024): Junior to senior Flutter roles, mentoring and scalable solutions."
            ),
            certifications=(
                "Working with the OpenAI API\n"
                "Introduction to Mobile App Development With Flutter\n"
                "Data Processing in Shell\n"
                "Understanding Data Science"
            ),
            skills_summary=(
                "JavaScript, Django REST Framework, React.js, Flutter, Riverpod, GetX, Provider, Firebase, CI/CD, "
                "Clean Architecture, MVVM, Performance Optimization"
            ),
            hourly_rate=5.00,
        )

        freelancer_users = [main_user]
        for i in range(1, 8):
            user = self._upsert_user(
                User,
                username=f"user{i}",
                email=f"user{i}@gigcloud.dev",
                password="user12345",
                role=User.ROLE_FREELANCER,
                phone_number=f"0300000000{i}",
                first_name=f"Freelancer{i}",
                last_name="GigCloud",
                is_verified=True,
            )
            self._upsert_profile(
                user,
                full_name=f"Freelancer {i}",
                headline="Freelancer on GigCloud",
                bio="Demo freelancer profile for marketplace testing.",
                location="Pakistan",
                website_url="",
                github_url=f"https://github.com/demo-user{i}",
                linkedin_url="",
                education="BS Computer Science",
                experience="Worked on Flutter and web projects.",
                certifications="Open source contributor",
                skills_summary="Flutter, Django, React",
                hourly_rate=6 + i,
            )
            freelancer_users.append(user)

        clients = []
        for i in range(1, 4):
            client = self._upsert_user(
                User,
                username=f"client{i}",
                email=f"client{i}@gigcloud.dev",
                password="user12345",
                role=User.ROLE_CLIENT,
                phone_number=f"0311111111{i}",
                first_name=f"Client{i}",
                last_name="GigCloud",
                is_verified=True,
            )
            clients.append(client)

        self._upsert_super_admin(User)

        # Remove previous demo-generated data so each run is clean and deterministic.
        demo_freelancer_ids = [u.id for u in freelancer_users]
        demo_client_ids = [u.id for u in clients]
        Review.objects.filter(reviewer_id__in=demo_client_ids + demo_freelancer_ids).delete()
        Booking.objects.filter(client_id__in=demo_client_ids).delete()
        Conversation.objects.filter(client_id__in=demo_client_ids).delete()
        Gig.objects.filter(owner_id__in=demo_freelancer_ids).delete()
        Notification.objects.filter(user_id__in=demo_client_ids + demo_freelancer_ids).delete()

        project_pool = [
            {
                "title": "Seekho",
                "desc": "Educational App built with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/Seekho",
                "apk_url": "https://github.com/jamalihassan0307/Seekho/releases/download/1.0.1/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/seekho.png",
            },
            {
                "title": "Elderly-Exercisec-App",
                "desc": "Fitness app for elderly users with Flutter and SQLite.",
                "project_url": "https://github.com/jamalihassan0307/Elderly-Exercisec-App",
                "apk_url": "https://github.com/jamalihassan0307/Elderly-Exercisec-App/releases/download/1.1.0/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/elderly-Exercisec-App.png",
            },
            {
                "title": "ChatGPT-APP",
                "desc": "AI chat and image app using Flutter and REST APIs.",
                "project_url": "https://github.com/jamalihassan0307/ChatGPT-APP",
                "apk_url": "https://github.com/jamalihassan0307/ChatGPT-APP/releases/download/1.1.0/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/chatgpt-app.png",
            },
            {
                "title": "PetShop",
                "desc": "Pet care app with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/PetShop",
                "apk_url": "https://github.com/jamalihassan0307/PetShop/releases/download/1.1.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/pet_shop.png",
            },
            {
                "title": "Black Stage",
                "desc": "Social and streaming app with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/Black-Stage",
                "apk_url": "https://github.com/jamalihassan0307/Black-Stage/releases/download/1.1.0/app-debug.apk",
                "demo_url": "",
                "screenshot": "screenshots/Black_Stage.png",
            },
            {
                "title": "YTHub",
                "desc": "YouTube browser built with Flutter and Google APIs.",
                "project_url": "https://github.com/jamalihassan0307/YTHub",
                "apk_url": "https://github.com/jamalihassan0307/YTHub/releases/download/1.1.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/YTHub.png",
            },
            {
                "title": "Travel Blogging",
                "desc": "Travel blogging platform with React and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/travel-blogging-platfoam",
                "apk_url": "",
                "demo_url": "https://jamalihassan0307.github.io/travel-blogging-platfoam/",
                "screenshot": "screenshots/traval-blogging.png",
            },
            {
                "title": "IQRA",
                "desc": "Islamic app with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/IQRA",
                "apk_url": "https://github.com/jamalihassan0307/IQRA/releases/download/1.0.0/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/iqra.png",
            },
            {
                "title": "ShopEase",
                "desc": "Shopping app with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/ShopEase",
                "apk_url": "https://github.com/jamalihassan0307/ShopEase/releases/download/1.0.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/ShopEase.png",
            },
            {
                "title": "HealthConnect",
                "desc": "Healthcare platform with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/HealthConnect",
                "apk_url": "https://github.com/jamalihassan0307/HealthConnect/releases/download/1.0.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/healthconnect.png",
            },
            {
                "title": "Course Tracker",
                "desc": "Learning progress app with Flutter and SQLite.",
                "project_url": "https://github.com/jamalihassan0307/Course-Tracker",
                "apk_url": "https://github.com/jamalihassan0307/Course-Tracker/releases/download/1.0.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/course_tracker.png",
            },
            {
                "title": "Snab Budget",
                "desc": "Budget management app built with Flutter and Dart.",
                "project_url": "https://github.com/jamalihassan0307/Snab-Budget",
                "apk_url": "https://github.com/jamalihassan0307/Snab-Budget/releases/download/1.0.1/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/budget.png",
            },
            {
                "title": "LudoVerse",
                "desc": "Ludo game app built with Flutter.",
                "project_url": "https://github.com/jamalihassan0307/LudoVerse",
                "apk_url": "https://github.com/jamalihassan0307/LudoVerse/releases/download/1.0.1/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/ludo_verse.png",
            },
            {
                "title": "Furniture Purchasing App",
                "desc": "Furniture shopping app developed with Flutter.",
                "project_url": "https://github.com/jamalihassan0307/Furniture-Purchesing-App",
                "apk_url": "https://github.com/jamalihassan0307/Furniture-Purchesing-App/releases/download/1.0.0/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/Furniture-Purchesing-App.png",
            },
            {
                "title": "EasyVid",
                "desc": "Video downloader app built with Flutter.",
                "project_url": "https://github.com/jamalihassan0307/EasyVid",
                "apk_url": "https://github.com/jamalihassan0307/EasyVid/releases/download/1.0.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/EasyVid.png",
            },
            {
                "title": "Flutter Passkeys Authentication",
                "desc": "Biometric and passkey authentication demo app.",
                "project_url": "https://github.com/jamalihassan0307/Flutter-passkeys-authentication",
                "apk_url": "https://github.com/jamalihassan0307/Flutter-passkeys-authentication/releases/download/1.0.1/app-arm64-v8a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/passkey.png",
            },
            {
                "title": "Food Dairy",
                "desc": "Nutrition tracking app with Flutter and SQLite.",
                "project_url": "https://github.com/jamalihassan0307/Food-Dairy-app-sql",
                "apk_url": "https://github.com/jamalihassan0307/Food-Dairy-app-sql/releases/download/1.0.0/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/food_dairy.png",
            },
            {
                "title": "PetCare-Pro",
                "desc": "Pet health application built with Flutter.",
                "project_url": "https://github.com/jamalihassan0307/PetCare-Pro",
                "apk_url": "https://github.com/jamalihassan0307/PetCare-Pro/releases/download/1.0.1/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/pet_health_banner.png",
            },
            {
                "title": "TaxTip",
                "desc": "Tax management app for Flutter users.",
                "project_url": "https://github.com/jamalihassan0307/TaxTip",
                "apk_url": "https://github.com/jamalihassan0307/TaxTip/releases/download/1.0.1/app-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/taxtip.png",
            },
            {
                "title": "UI Kit",
                "desc": "UI animations and reusable Flutter UI kit.",
                "project_url": "https://github.com/jamalihassan0307/Ui-kit",
                "apk_url": "https://github.com/jamalihassan0307/Ui-kit/releases/download/1.0.0/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/ui-kit.png",
            },
            {
                "title": "Flutter Cake App",
                "desc": "Cake ordering mobile application using Flutter.",
                "project_url": "https://github.com/jamalihassan0307/Flutter-Cake-App",
                "apk_url": "https://github.com/jamalihassan0307/Flutter-Cake-App/blob/main/APK/app-armeabi-v7a-release.apk",
                "demo_url": "",
                "screenshot": "screenshots/cake_app.png",
            },
            {
                "title": "7 Skies Solution",
                "desc": "Educational management application with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/7Skies",
                "apk_url": "https://github.com/jamalihassan0307/7Skies/releases/download/1.0.0/app.apk",
                "demo_url": "",
                "screenshot": "screenshots/7skies.png",
            },
            {
                "title": "Snab Business",
                "desc": "Business and finance app prototype with Flutter.",
                "project_url": "https://github.com/jamalihassan0307/Snab-Business",
                "apk_url": "",
                "demo_url": "",
                "screenshot": "screenshots/banner_snabb_busines.png",
            },
            {
                "title": "Simple Ludo",
                "desc": "Simple Ludo app with Flutter.",
                "project_url": "https://github.com/jamalihassan0307/Simple-Ludo",
                "apk_url": "https://github.com/jamalihassan0307/Simple-Ludo/releases/download/1.0.0/app-debug.1.apk",
                "demo_url": "",
                "screenshot": "screenshots/Ludo-app.png",
            },
            {
                "title": "Healthcare Management System",
                "desc": "Healthcare management application with Flutter and Firebase.",
                "project_url": "https://github.com/jamalihassan0307/Healthcare-Management-System",
                "apk_url": "",
                "demo_url": "",
                "screenshot": "screenshots/Healthcare_Management_System.png",
            },
        ]

        created_gigs = []
        for idx, freelancer in enumerate(freelancer_users):
            for offset in range(2):
                project = project_pool[(idx * 2 + offset) % len(project_pool)]
                screenshot_path = project.get("screenshot", "")
                image_url = f"{self.RAW_GITHUB_SCREENSHOT_BASE}{screenshot_path}" if screenshot_path else ""
                gig, _ = Gig.objects.update_or_create(
                    owner=freelancer,
                    title=f"{project['title']} by {freelancer.username}",
                    defaults={
                        "description": project["desc"],
                        "category": "mobile",
                        "skill_tags": "Flutter, Firebase, Django, API",
                        "project_url": project["project_url"],
                        "external_image_url": image_url,
                        "apk_url": project["apk_url"],
                        "demo_url": project["demo_url"],
                        "price_per_hour": 5 + idx,
                        "delivery_time_days": 3 + offset,
                        "is_active": True,
                        "is_booked": False,
                    },
                )
                created_gigs.append(gig)

        self._seed_conversations_and_deals(clients, freelancer_users, created_gigs)

        self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
        self.stdout.write(self.style.SUCCESS("Freelancers: jamalhassan0307, user1-user7 (password: user12345)"))
        self.stdout.write(self.style.SUCCESS("Clients: client1-client3 (password: user12345)"))
        self.stdout.write(self.style.SUCCESS("Super admin: username=a email=a@g.com password=123"))

    def _upsert_user(self, User, username, email, password, role, phone_number, first_name, last_name, is_verified):
        user, _ = User.objects.update_or_create(
            username=username,
            defaults={
                "email": email,
                "role": role,
                "phone_number": phone_number,
                "first_name": first_name,
                "last_name": last_name,
                "is_verified": is_verified,
            },
        )
        user.set_password(password)
        user.save()
        return user

    def _upsert_profile(
        self,
        user,
        full_name,
        headline,
        bio,
        location,
        website_url,
        github_url,
        linkedin_url,
        education,
        experience,
        certifications,
        skills_summary,
        hourly_rate,
    ):
        FreelancerProfile.objects.update_or_create(
            user=user,
            defaults={
                "full_name": full_name,
                "headline": headline,
                "bio": bio,
                "location": location,
                "website_url": website_url,
                "github_url": github_url,
                "linkedin_url": linkedin_url,
                "education": education,
                "experience": experience,
                "certifications": certifications,
                "skills_summary": skills_summary,
                "hourly_rate": hourly_rate,
            },
        )

    def _upsert_super_admin(self, User):
        admin, created = User.objects.get_or_create(username="a")
        admin.email = "a@g.com"
        admin.role = User.ROLE_FREELANCER
        admin.is_staff = True
        admin.is_superuser = True
        admin.is_active = True
        admin.is_verified = True
        admin.set_password("123")
        admin.save()
        return created

    def _seed_conversations_and_deals(self, clients, freelancers, gigs):
        primary_client = clients[0]
        primary_freelancer = freelancers[0]
        target_gig = gigs[0]

        conversation, _ = Conversation.objects.get_or_create(
            gig=target_gig,
            client=primary_client,
            freelancer=primary_freelancer,
        )
        Message.objects.filter(conversation=conversation).delete()
        Message.objects.create(conversation=conversation, sender=primary_client, content="Hi, I want this gig. Is $4/hour possible?", offer_rate=4)
        Message.objects.create(conversation=conversation, sender=primary_freelancer, content="I can do $4.5/hour with quality delivery.", offer_rate=4.5)
        Message.objects.create(conversation=conversation, sender=primary_client, content="Great, accepted at $4.5/hour. Let's proceed.", offer_rate=4.5)

        booking, _ = Booking.objects.update_or_create(
            conversation=conversation,
            defaults={
                "gig": target_gig,
                "client": primary_client,
                "freelancer": primary_freelancer,
                "proposed_rate": 4.5,
                "final_rate": 4.5,
                "hours": 12,
                "status": Booking.STATUS_RELEASED,
                "accepted_at": timezone.now(),
                "released_at": timezone.now(),
            },
        )
        target_gig.is_booked = False
        target_gig.save(update_fields=["is_booked"])

        Review.objects.update_or_create(
            booking=booking,
            defaults={
                "gig": target_gig,
                "reviewer": primary_client,
                "reviewed_user": primary_freelancer,
                "rating": 5,
                "comment": "Excellent communication and top-quality delivery.",
            },
        )

        for i in range(1, 4):
            client = clients[i % len(clients)]
            freelancer = freelancers[i]
            gig = gigs[i]
            conv, _ = Conversation.objects.get_or_create(gig=gig, client=client, freelancer=freelancer)
            if not conv.messages.exists():
                Message.objects.create(conversation=conv, sender=client, content="Hello, can you start this project this week?")
                Message.objects.create(conversation=conv, sender=freelancer, content="Yes, I can start immediately.")
            booking_status = Booking.STATUS_ACCEPTED if i % 2 == 0 else Booking.STATUS_SUBMITTED
            Booking.objects.update_or_create(
                conversation=conv,
                defaults={
                    "gig": gig,
                    "client": client,
                    "freelancer": freelancer,
                    "proposed_rate": 6 + i,
                    "final_rate": 6 + i,
                    "hours": 8 + i,
                    "status": booking_status,
                    "accepted_at": timezone.now(),
                },
            )
            gig.is_booked = True
            gig.save(update_fields=["is_booked"])

        for user in clients + freelancers[:4]:
            Notification.objects.create(
                user=user,
                title="Demo notification",
                body="You have new chat updates and booking activity in GigCloud.",
                kind=Notification.TYPE_INFO,
                is_read=False,
            )
            Notification.objects.create(
                user=user,
                title="Booking status updated",
                body="A booking moved to a new status in your conversation.",
                kind=Notification.TYPE_BOOKING,
                is_read=False,
            )
