import json
from decimal import Decimal
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings


class GatewayError(Exception):
    """Base error for payment gateway communication."""


class GatewayTransportError(GatewayError):
    """The request may have reached the provider, but no reliable response arrived."""


class GatewayRejected(GatewayError):
    """The provider rejected a payment request."""

    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


def _post(endpoint, payload):
    url = f"{settings.ZARINPAL_API_BASE_URL.rstrip('/')}/pg/v4/payment/{endpoint}"
    request = Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Accept': 'application/json',
            'Content-Type': 'application/json',
        },
        method='POST',
    )

    try:
        with urlopen(request, timeout=settings.ZARINPAL_TIMEOUT_SECONDS) as response:
            raw_body = response.read().decode('utf-8')
    except HTTPError as exc:
        try:
            raw_body = exc.read().decode('utf-8')
        except (OSError, UnicodeDecodeError) as body_error:
            raise GatewayTransportError('ZarinPal returned an unreadable error response.') from body_error
    except (URLError, TimeoutError, OSError) as exc:
        raise GatewayTransportError('Could not reliably contact ZarinPal.') from exc

    try:
        result = json.loads(raw_body)
    except (TypeError, ValueError) as exc:
        raise GatewayTransportError('ZarinPal returned an invalid response.') from exc

    if not isinstance(result, dict):
        raise GatewayTransportError('ZarinPal returned an invalid response.')
    return result


def _merchant_id():
    merchant_id = settings.ZARINPAL_MERCHANT_ID
    if not merchant_id:
        raise GatewayRejected('ZARINPAL_MERCHANT_ID is not configured.')
    return merchant_id


def _amount_in_rial(amount_toman):
    amount = Decimal(str(amount_toman))
    if amount <= 0 or amount != amount.to_integral_value():
        raise GatewayRejected('Payment amount must be a positive whole Toman amount.')
    return int(amount * Decimal('10'))


def request_payment(*, amount_toman, description, callback_url, mobile=None):
    amount_rial = _amount_in_rial(amount_toman)
    metadata = {}
    if mobile:
        metadata['mobile'] = str(mobile)

    payload = {
        'merchant_id': _merchant_id(),
        'amount': amount_rial,
        'callback_url': callback_url,
        'description': str(description)[:255],
    }
    if metadata:
        payload['metadata'] = metadata

    response = _post('request.json', payload)
    data = response.get('data') or {}
    try:
        code = int(data.get('code'))
    except (TypeError, ValueError):
        code = 0

    authority = data.get('authority')
    if code != 100 or not authority:
        errors = response.get('errors') or []
        message = 'ZarinPal did not create a payment session.'
        if errors and isinstance(errors, list) and isinstance(errors[0], dict):
            message = str(errors[0].get('message') or message)
            try:
                code = int(errors[0].get('code', code))
            except (TypeError, ValueError):
                pass
        raise GatewayRejected(message, code=code)

    return {
        'code': code,
        'authority': str(authority),
        'message': str(data.get('message') or 'Success'),
        'amount_rial': amount_rial,
    }


def verify_payment(*, amount_toman, authority):
    amount_rial = _amount_in_rial(amount_toman)
    response = _post('verify.json', {
        'merchant_id': _merchant_id(),
        'amount': amount_rial,
        'authority': authority,
    })
    data = response.get('data') or {}
    try:
        code = int(data.get('code'))
    except (TypeError, ValueError):
        code = 0

    return {
        'code': code,
        'message': str(data.get('message') or ''),
        'ref_id': data.get('ref_id'),
        'amount_rial': amount_rial,
    }


def payment_url(authority):
    return f"{settings.ZARINPAL_STARTPAY_BASE_URL.rstrip('/')}/{authority}"
