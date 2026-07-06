from django.core.mail import send_mail
from django.conf import settings

RESET_PASSWORD_TEMPLATE = """
<h2>Password Reset Request</h2>
            <p>Hi <strong>{user.college_id}</strong>,</p>
            <p>Click the button below to reset your password. 
               This link expires in <strong>10 minutes</strong>.</p>
            <a href="{reset_link}"
               style="background:#4F46E5;color:white;padding:12px 24px;
                      border-radius:6px;text-decoration:none;">
                Reset Password
            </a>
            <p>If you didn't request this, ignore this email.</p>
"""


def send_rest_password_email(user, code):
    reset_link = f"{settings.FRONTEND_URL}/password-reset/confirm?code={code}"

    send_mail(
        subject="CampusHub Password Reset",
        message="",  # plain text fallback
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=RESET_PASSWORD_TEMPLATE.format(user=user, reset_link=reset_link),
        fail_silently=False,
    )
