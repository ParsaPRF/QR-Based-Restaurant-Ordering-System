# Notifications — Current State

There is no separate `notifications` Django app, `Notification`, `NotificationAttempt`, or `NotificationTemplate` model in the current repository.

OTP delivery is called from `customer_auth` through `apps.customer_auth.services.sms.send_otp_sms`:

- `console` provider is development-only, requires Django DEBUG, masks the phone number and prints the OTP to backend logs.
- `kavenegar` provider uses the Verify Lookup API and requires `SMS_API_KEY`, `SMS_TEMPLATE_NAME`, and configured timeout.
- Provider errors are normalized to `SMSDeliveryError`; raw provider details are not returned to the customer.

The OTP challenge itself is generated/verified by Customer Auth and stored temporarily in Redis. SMS sending is not the owner of OTP validity.

A future Notifications app may be justified when the product needs delivery-attempt history, templates, retries, status callbacks, order-ready notifications, or multiple channels. These capabilities are not current MVP features.
