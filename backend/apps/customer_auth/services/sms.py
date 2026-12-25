import os
import stat
import logging
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from kavenegar import APIException, HTTPException, KavenegarAPI

from apps.identity.validators import phone_number_validator

logger = logging.getLogger(__name__)

class SMSDeliveryError(Exception):
    """Raised when an SMS provider cannot accept an OTP request."""


def send_otp_sms(phone_number: str, otp: str) -> None:
    # Validate the phone number before contacting the provider.
    if not isinstance(phone_number, str):
        raise ValueError("Phone number must be a string.")

    phone_number = phone_number.strip()
    phone_number_validator(phone_number)

    # Only six-digit OTP values are accepted by this service.
    if not isinstance(otp, str) or not otp.isdigit() or len(otp) != 6:
        raise ValueError("OTP must contain exactly six digits.")
    # Only a reserved fictional number can use this demo transport.
    if settings.SMS_PROVIDER == "terminal_demo":
        from django.contrib.auth import get_user_model

        if phone_number != "+12025550123" or get_user_model().objects.filter(
            phone_number=phone_number
        ).exclude(staff_role="CUSTOMER", is_staff=False, is_superuser=False).exists():
            raise SMSDeliveryError("Not a demo customer.")
        try:
            fd = os.open("/run/qr-demo-code", os.O_WRONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            with os.fdopen(fd, "wb", buffering=0) as pipe:
                if not stat.S_ISFIFO(os.fstat(fd).st_mode):
                    raise SMSDeliveryError("Expected a private pipe.")
                pipe.write(f"Demo OTP: {otp}\n".encode())
        except OSError as exc:
            raise SMSDeliveryError("Open the demo terminal first.") from exc
        return


    # Development-only OTP delivery through the Django console.
    if settings.SMS_PROVIDER == "console":
        if not settings.DEBUG:
            raise ImproperlyConfigured(
                "Console SMS provider is only available in DEBUG mode."
            )

        masked_phone = f"{phone_number[:4]}***{phone_number[-2:]}"
        logger.warning(
            "DEVELOPMENT OTP | phone=%s | code=%s",
            masked_phone,
            otp,
        )
        return
    
    # Ensure that the configured provider is supported.
    if settings.SMS_PROVIDER != "kavenegar":
        raise ImproperlyConfigured(
            "Unsupported SMS provider."
        )

    # Do not attempt delivery without the required credentials.
    if not settings.SMS_API_KEY:
        raise ImproperlyConfigured(
            "SMS_API_KEY must be configured."
        )

    if not settings.SMS_TEMPLATE_NAME:
        raise ImproperlyConfigured(
            "SMS_TEMPLATE_NAME must be configured."
        )

    # Kavenegar Verify Lookup sends OTP through an approved template.
    params = {
        "receptor": phone_number,
        "template": settings.SMS_TEMPLATE_NAME,
        "token": otp,
        "type": "sms",
    }

    try:
        
        client = KavenegarAPI(
            settings.SMS_API_KEY,
            timeout=settings.SMS_TIMEOUT,
        )


        client.verify_lookup(params)

    except APIException as exc:
        detail = exc.args[0] if exc.args else "Unknown Kavenegar API error"

        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", errors="replace")

        logger.warning("Kavenegar API error: %s", detail)

        raise SMSDeliveryError(
            "Kavenegar could not accept the OTP request."
        ) from None

    except HTTPException as exc:
        cause = exc.args[0] if exc.args else None
        response = getattr(cause, "response", None)

        logger.warning(
            "Kavenegar HTTP error: type=%s status=%s",
            type(cause).__name__ if cause is not None else type(exc).__name__,
            getattr(response, "status_code", None),
        )

        raise SMSDeliveryError(
            "Kavenegar could not accept the OTP request."
        ) from None
