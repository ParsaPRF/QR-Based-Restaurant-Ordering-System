from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.customer_auth.services.sms import SMSDeliveryError, send_otp_sms
from apps.identity.models import User


@override_settings(SMS_PROVIDER="terminal_demo", DEBUG=False)
class TerminalDemoTests(TestCase):
    @patch("apps.customer_auth.services.sms.os.open")
    def test_other_numbers_never_reach_pipe(self, open_pipe):
        with self.assertRaises(SMSDeliveryError):
            send_otp_sms("+12025550124", "123456")
        open_pipe.assert_not_called()

    @patch("apps.customer_auth.services.sms.os.open")
    def test_privileged_account_never_reaches_pipe(self, open_pipe):
        User.objects.create(phone_number="+12025550123", is_staff=True)
        with self.assertRaises(SMSDeliveryError):
            send_otp_sms("+12025550123", "123456")
        open_pipe.assert_not_called()

    @patch("apps.customer_auth.services.sms.os.open", side_effect=OSError)
    def test_no_listener_fails_closed(self, open_pipe):
        with self.assertRaises(SMSDeliveryError):
            send_otp_sms("+12025550123", "123456")
        open_pipe.assert_called_once()
