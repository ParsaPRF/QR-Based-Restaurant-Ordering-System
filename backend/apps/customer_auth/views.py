from django.conf import settings
from django.core.exceptions import (
    ImproperlyConfigured,
    ObjectDoesNotExist,
)
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import (
    csrf_protect,
    ensure_csrf_cookie,
)
from django.views.decorators.http import require_GET

from redis.exceptions import RedisError

from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.customer_auth.serializers import (
    OTPRequestSerializer,
    OTPVerifySerializer,
    TokenVersionRefreshSerializer,
    DetailResponseSerializer,
    OTPRequestRateLimitedResponseSerializer,
    OTPVerifyResponseSerializer,
    AccessTokenResponseSerializer,
    StaffProfileResponseSerializer,
)

from apps.customer_auth.services.customer import (
    get_or_create_verified_customer,
)
from apps.customer_auth.services.otp import (
    OTPVerificationResult,
    verify_otp,
)
from apps.customer_auth.services.otp_request import request_otp
from apps.customer_auth.services.sms import (
    SMSDeliveryError,
    send_otp_sms,
)
from apps.customer_auth.services.token_revocation import (
    revoke_current_session,
    revoke_all_sessions,

)


from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)

@method_decorator(csrf_protect, name="dispatch")
class OTPRequestView(APIView):
    # OTP requests are public and do not require an existing JWT.
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="customer_auth_otp_request",
        tags=["Customer Authentication"],
        request=OTPRequestSerializer,
        parameters=[
            OpenApiParameter(
                name="X-CSRFToken",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
                description="CSRF token دریافت‌شده از endpoint مربوط به csrf.",
            ),
        ],
        responses={
            200: DetailResponseSerializer,
            400: OpenApiResponse(
                description="اطلاعات ورودی نامعتبر است.",
            ),
            403: OpenApiResponse(
                description="CSRF validation failed.",
            ),
            429: OTPRequestRateLimitedResponseSerializer,
            503: DetailResponseSerializer,
        },
    )
    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data["phone_number"]

        # Use the direct connection address, not an untrusted forwarded header.
        client_ip = request.META.get("REMOTE_ADDR", "")

        try:
            decision = request_otp(
                phone_number=phone_number,
                client_ip=client_ip,
                sms_sender=send_otp_sms,
            )

        except RedisError:
            # Do not allow OTP requests when Redis is unavailable.
            return Response(
                {"detail": "OTP service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except (ImproperlyConfigured, SMSDeliveryError):
            # Do not expose configuration or SMS provider details.
            return Response(
                {"detail": "OTP service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if not decision.allowed:
            response = Response(
                {
                    "detail": "Too many OTP requests. Try again later.",
                    "retry_after": decision.retry_after,
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

            response["Retry-After"] = str(decision.retry_after)
            return response

        return Response(
            {"detail": "OTP request accepted."},
            status=status.HTTP_200_OK,
        )

@method_decorator(csrf_protect, name="dispatch")
class OTPVerifyView(APIView):
    # OTP verification does not require an existing JWT.
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="customer_auth_otp_verify",
        tags=["Customer Authentication"],
        request=OTPVerifySerializer,
        parameters=[
            OpenApiParameter(
                name="X-CSRFToken",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
                description="CSRF token دریافت‌شده از endpoint مربوط به csrf.",
            ),
        ],
        responses={
            200: OTPVerifyResponseSerializer,
            400: OpenApiResponse(
                description="کد تأیید نامعتبر یا منقضی شده است.",
            ),
            403: OpenApiResponse(
                description="CSRF validation failed.",
            ),
            429: DetailResponseSerializer,
            503: DetailResponseSerializer,
        },
    )
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data["phone_number"]
        otp = serializer.validated_data["otp"]

        try:
            verification_result = verify_otp(
                phone_number=phone_number,
                otp=otp,
            )

        except (RedisError, ImproperlyConfigured):
            return Response(
                {"detail": "OTP service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if verification_result == OTPVerificationResult.INVALID:
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if verification_result == OTPVerificationResult.EXPIRED:
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if verification_result == OTPVerificationResult.LOCKED:
            return Response(
                {"detail": "Too many incorrect verification attempts."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        # Create a verified customer or update an existing customer.
        user = get_or_create_verified_customer(phone_number)

        # Never issue tokens to inactive accounts.
        if not user.is_active:
            return Response(
                {"detail": "This account cannot sign in."},
                status=status.HTTP_403_FORBIDDEN,
            )

        refresh = RefreshToken.for_user(user)

        # Store the user's current token generation in the JWT.
        refresh["token_version"] = user.token_version

        access = str(refresh.access_token)

        response = Response(
            {
                "detail": "Phone number verified successfully.",
                "access": access,
                "token_type": "Bearer",
            },
            status=status.HTTP_200_OK,
        )

        set_refresh_cookie(response, str(refresh))

        return response

class StaffProfileView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="customer_auth_staff_profile",
        tags=["Customer Authentication"],
        responses={
            200: StaffProfileResponseSerializer,
            401: OpenApiResponse(
                description="احراز هویت انجام نشده است.",
            ),
            403: DetailResponseSerializer,
        },
    )
    def get(self, request):
        role = request.user.staff_role

        if role not in {'KITCHEN', 'SERVICE', 'MANAGER'}:
            return Response(
                {'detail': 'This account does not have staff access.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response({
            'staff_role': role,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        })

@method_decorator(csrf_protect, name="dispatch")
class TokenRefreshCookieView(APIView):
    # Refresh tokens are validated through the HttpOnly cookie.
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="customer_auth_token_refresh",
        tags=["Customer Authentication"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="refresh_token",
                type=str,
                location=OpenApiParameter.COOKIE,
                required=True,
                description="کوکی HttpOnly که سرور هنگام ورود تنظیم می‌کند.",
            ),
            OpenApiParameter(
                name="X-CSRFToken",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
                description="CSRF token دریافت‌شده از endpoint مربوط به csrf.",
            ),
        ],
        responses={
            200: AccessTokenResponseSerializer,
            401: DetailResponseSerializer,
            403: OpenApiResponse(
                description="اعتبارسنجی CSRF ناموفق است.",
            ),
        },
    )
    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE_NAME)

        if not raw_refresh:
            return Response(
                {"detail": "Refresh token is missing."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = TokenVersionRefreshSerializer(
                data={"refresh": raw_refresh}
                )

        try:
            serializer.is_valid(raise_exception=True)

        except TokenError:
            response = Response(
                {"detail": "Refresh token is invalid or expired."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
            delete_refresh_cookie(response)
            return response

        except (AuthenticationFailed, ObjectDoesNotExist):
            # Reject tokens belonging to inactive or deleted accounts.
            response = Response(
                {"detail": "Refresh token is invalid or expired."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
            delete_refresh_cookie(response)
            return response

        data = serializer.validated_data

        response = Response(
            {
                "access": data["access"],
                "token_type": "Bearer",
            },
            status=status.HTTP_200_OK,
        )

        # SimpleJWT returns a new refresh token when rotation is enabled.
        new_refresh = data.get("refresh")

        if new_refresh:
            set_refresh_cookie(response, new_refresh)

        return response



REFRESH_COOKIE_NAME = "refresh_token"
REFRESH_COOKIE_PATH = "/api/v1/customer-auth/"


def set_refresh_cookie(response, refresh_token):
    # Keep refresh tokens inaccessible to JavaScript.
    lifetime = settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]

    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        max_age=int(lifetime.total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        path=REFRESH_COOKIE_PATH,
    )


def delete_refresh_cookie(response):
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path=REFRESH_COOKIE_PATH,
        samesite="Lax",
    )

@require_GET
@ensure_csrf_cookie
def csrf_token_view(request):
    return JsonResponse({
        "csrfToken": get_token(request),
    })


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    """
    Log out the user from the current device.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="customer_auth_logout",
        tags=["Customer Authentication"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="X-CSRFToken",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
            ),
            OpenApiParameter(
                name="refresh_token",
                type=str,
                location=OpenApiParameter.COOKIE,
                required=False,
                description="کوکی Refresh Token فعلی.",
            ),
        ],
        responses={
            200: DetailResponseSerializer,
            401: OpenApiResponse(
                description="احراز هویت انجام نشده است.",
            ),
            403: OpenApiResponse(
                description="اعتبارسنجی CSRF ناموفق است.",
            ),
        },
    )
    def post(self, request):
        # Read the refresh token from the HttpOnly cookie.
        raw_refresh_token = request.COOKIES.get(REFRESH_COOKIE_NAME)

        # Revoke the current access token and its matching refresh token.
        revoke_current_session(
            user=request.user,
            access_token=request.auth,
            raw_refresh_token=raw_refresh_token,
        )

        response = Response(
            {"detail": "Successfully logged out."},
            status=status.HTTP_200_OK,
        )

        # Remove the refresh token cookie from the current browser.
        delete_refresh_cookie(response)

        return response


@method_decorator(csrf_protect, name="dispatch")
class LogoutAllDevicesView(APIView):
    """
    Log out the user from all devices.
    """

    permission_classes = [IsAuthenticated]
    @extend_schema(
        operation_id="customer_auth_logout_all",
        tags=["Customer Authentication"],
        request=None,
        parameters=[
            OpenApiParameter(
                name="X-CSRFToken",
                type=str,
                location=OpenApiParameter.HEADER,
                required=True,
            ),
            OpenApiParameter(
                name="refresh_token",
                type=str,
                location=OpenApiParameter.COOKIE,
                required=False,
                description="کوکی Refresh Token فعلی.",
            ),
        ],
        responses={
            200: DetailResponseSerializer,
            401: OpenApiResponse(
                description="احراز هویت انجام نشده است.",
            ),
            403: OpenApiResponse(
                description="اعتبارسنجی CSRF ناموفق است.",
            ),
        },
    )
    def post(self, request):
        # Read the current refresh token from the HttpOnly cookie.
        raw_refresh_token = request.COOKIES.get(REFRESH_COOKIE_NAME)

        # Increment token_version to invalidate all existing sessions.
        revoke_all_sessions(
            user=request.user,
            raw_refresh_token=raw_refresh_token,
        )

        response = Response(
            {"detail": "Successfully logged out from all devices."},
            status=status.HTTP_200_OK,
        )

        # Remove the refresh token cookie from the current browser.
        delete_refresh_cookie(response)

        return response
