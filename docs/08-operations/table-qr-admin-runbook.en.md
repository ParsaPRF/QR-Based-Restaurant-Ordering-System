# Table QR Administration Runbook

## Purpose

This runbook explains how to generate, download, print, and rotate a restaurant table QR code using Django Admin.

## Prerequisites

- The table already exists in Django Admin.
- The administrator is authorized to manage restaurant tables.
- `FRONTEND_BASE_URL` points to the frontend address that customer devices can reach.
- The frontend is running and accessible through that address.

In the current Docker Compose configuration, the default frontend address is `http://localhost:8080`. This default is intended for access from the same computer. A phone cannot use the restaurant computer's `localhost` address. For phone scanning, configure a reachable LAN or public URL and make the frontend port reachable through the corresponding network interface. Review the [Docker Strategy](docker-strategy.en.md) before changing network exposure.

## Generate and Download a QR Code

1. Open the Django Admin site.
2. Go to **Restaurant Tables**.
3. Select exactly one table. The action rejects zero or multiple selected tables.
4. In the action selector, choose **Rotate QR token for one selected table** and run it.
5. Confirm that the result page displays the expected table number and customer URL.
6. Select **Download QR Code (PNG)** and save the image.
7. Test the downloaded image with a customer device before printing and attaching it to the table.

The generated customer URL follows this format:

```text
<FRONTEND_BASE_URL>/q/<token>
```

## Rotation and Recovery

Running the action again generates a new token and invalidates the previous QR immediately. If a printed code is lost, exposed, or must be replaced, run the action for that table again, download the new PNG, and replace every physical copy of the old code.

The raw token is generated using `secrets.token_urlsafe(32)`. The database stores only its SHA-256 digest in `qr_token_digest`; the raw token is returned to the QR-generation flow once and is not recoverable from the database. Treat the displayed URL and downloaded QR image as credentials: do not publish them in logs, screenshots, issue trackers, or source control.

## Troubleshooting

| Symptom | Check |
|---|---|
| The action reports that exactly one table must be selected | Select one table row only. |
| The QR page opens but the phone cannot load the URL | Replace `localhost` with a host address reachable by the phone, configure the frontend network binding/firewall, then generate a new QR. |
| A previously printed QR no longer resolves | The token may have been rotated. Download and print the latest QR from Django Admin. |
| The download link is missing or the page fails | Rebuild and recreate the backend container so the current admin code, template, and `qrcode[pil]` dependency are included in the image. |

## Operational Notes

- Generate and print a separate QR for each table.
- Do not rotate a QR code as a routine step; every rotation invalidates the previously printed code.
- The QR token identifies the table. The separate `TableSession` flow establishes the customer's active table context.
- A valid QR does not bypass customer authentication or other order-placement requirements.
