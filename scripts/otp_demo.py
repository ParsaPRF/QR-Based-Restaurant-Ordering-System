#!/usr/bin/env python3
"""Exercise the project OTP service with ephemeral state, without login or SMS."""
import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from getpass import getpass

from django.conf import settings


def main():
    os.umask(0o077)
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "backend"))
    allowed = (root / ".demo-phone").read_text().strip()
    if input("Test number (+98...): ").strip() != allowed:
        sys.exit("This number is not enabled for testing.")
    with tempfile.TemporaryDirectory() as tmp:
        sock = Path(tmp) / "otp.sock"
        settings.configure(
            DEBUG=False, REDIS_URL="unix://" + str(sock), REDIS_KEY_PREFIX="demo",
            OTP_IDENTIFIER_SECRET=secrets.token_hex(32),
            OTP_DIGEST_SECRET=secrets.token_hex(32),
            OTP_CHALLENGE_TTL=120, OTP_MAX_ATTEMPTS=5,
        )
        from apps.customer_auth.services.otp import (
            create_otp_challenge, verify_otp, OTPVerificationResult,
        )
        with subprocess.Popen([
            "redis-server", "--port", "0", "--unixsocket", str(sock),
            "--unixsocketperm", "700", "--dir", tmp, "--save", "",
            "--appendonly", "no", "--logfile", os.devnull,
        ]) as server:
            try:
                for _ in range(100):
                    if sock.exists():
                        break
                    time.sleep(.025)
                code = create_otp_challenge(allowed)
                print("Demo only | 120 seconds | OTP:", code, flush=True)
                for _ in range(5):
                    result = verify_otp(allowed, getpass("Enter demo OTP: "))
                    print(result.value)
                    if result != OTPVerificationResult.INVALID:
                        break
            finally:
                server.terminate()


if __name__ == "__main__":
    main()
