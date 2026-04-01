from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import BloodRequest

@receiver(post_save, sender=BloodRequest)
def send_request_notification(sender, instance, created, **kwargs):
    if created:
        subject = f"Blood Request Submitted: {instance.blood_type}"
        message = f"""
        New blood request submitted:

        Requester: {instance.requester_name}
        Email: {instance.requester_email}
        Phone: {instance.requester_phone}
        Blood Type: {instance.blood_type}
        Units Needed: {instance.units_needed}
        Hospital: {instance.hospital_name}
        Urgency: {instance.urgency}
        Notes: {instance.notes}

        Please review and process.
        """
        from_email = 'your-email@gmail.com'  # Should match settings
        recipient_list = ['admin@bloodbank.com']  # Replace with actual admin email

        # Enhanced for emergency
        if instance.emergency:
            subject = f"🚨 EMERGENCY Blood Request: {instance.blood_type}"
            message = f"""
🚨 EMERGENCY REQUEST - PRIORITY PROCESSING REQUIRED!

Requester: {instance.requester_name}
Email: {instance.requester_email}
Phone: {instance.requester_phone}
Blood Type: {instance.blood_type}
Units Needed: {instance.units_needed}
Hospital: {instance.hospital_name}
Urgency: {instance.urgency} (EMERGENCY)
Notes: {instance.notes}

IMMEDIATE ACTION REQUIRED!
            """
        send_mail(subject, message, from_email, recipient_list)
