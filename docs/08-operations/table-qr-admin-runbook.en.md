# Table and QR Management Runbook

## Purpose

This runbook describes table administration and the QR-token lifecycle through the React Management portal. Django Admin remains available for technical support and trusted superuser operations.

## Prerequisites

- A table-management account is active and has `staff_role=MANAGER`.
- Backend, PostgreSQL, Redis, and Frontend services are running.
- `FRONTEND_BASE_URL` points to the frontend address that customer devices can reach.
- The manager can sign in through `/management/login`.

Open `/management/tables` in the React portal. With the example Docker environment, the frontend host port is `8080`; use the actual `APP_PORT` in your environment. The local integration environment used during the 2026-12-21 validation used `8082`.

A phone cannot use the restaurant computer's `localhost` address. For QR scanning from a phone, set `FRONTEND_BASE_URL` to a reachable LAN or public origin, configure the frontend network binding and firewall, and ensure the QR points to that origin. Do not expose the HTTP/DEBUG demo directly to the public internet.

## Create a table and issue its first QR

1. Open **Management → Tables** (`/management/tables`).
2. Select **Add table** and enter a one-to-three-digit table number and a six-digit manual access code.
3. Submit the form. The backend creates the table, stores the access-code hash, and issues its first QR token.
4. The one-time result displays the access code, QR URL, QR image, and QR expiry timestamp. Save the access code and QR image before closing the result dialog; they are not returned by later list/detail requests.
5. Use **Download PNG** to save the QR image or **Print QR** to open the browser print dialog. Allow pop-ups for the management site if the print window is blocked.
6. Test the final printed or downloaded image with a customer device before placing it on the table.

The QR URL format is:

```text
<FRONTEND_BASE_URL>/q/<token>
```

Treat the raw access code, QR URL, and QR image as credentials. Do not place them in logs, screenshots, issue trackers, chats, or source control.

## Table operations

- **Edit table number:** the table number can be changed through the table detail PATCH operation. The API accepts one to three digits and normalizes Persian/Arabic digits.
- **Reset access code:** enter a new six-digit code. The new raw code is shown once. This operation does not rotate or revoke the QR token.
- **Activate table:** makes an inactive table available again. A QR token that is still within its lifetime can be used after the table is activated.
- **Deactivate table:** makes QR resolution and manual access unavailable and revokes the table's active sessions. This differs from QR-only revocation.

## QR expiry, rotation, and revocation

The default QR lifetime is 30 days (`TABLE_QR_TOKEN_TTL_SECONDS=2592000`). The value is measured in seconds and must be greater than zero. It is independent of `TABLE_SESSION_TTL_SECONDS` (default 4 hours). A QR scan is accepted only when the digest matches, the expiry timestamp is in the future, and the table is active. No background job is required for expiry enforcement; the token is rejected when it is resolved after its expiry time.

- **Rotate one QR:** choose **New QR** for the table and confirm. The previous token becomes invalid immediately, a new token is created, and a new expiry timestamp is assigned. Replace every printed copy of the old QR.
- **Revoke one QR:** choose **Revoke QR** and confirm. The QR token and its expiry are cleared. The table's active sessions are not revoked.
- **Revoke all QR tokens:** use **Revoke all QRs** only during a planned rotation/security response. Confirm the global action. The API reports `revoked_count` and `revoked_at`; it does not issue replacement tokens. Active table sessions and in-progress orders remain intact. Issue and distribute replacement QR codes for each table that needs one.

Migration `tables.0002_restauranttable_qr_token_expires_at` assigned an expiry time to QR tokens that existed when it was applied. The configured TTL at migration time was used. Changing `TABLE_QR_TOKEN_TTL_SECONDS` later applies to newly generated/rotated QR tokens only; it does not extend or shorten existing stored timestamps. Rotate an existing QR to give it a new lifetime.

The manager list reports QR-token state separately from table activation:

| `qr_status` | Meaning |
|---|---|
| `active` | A QR digest exists and its expiry is in the future |
| `expired` | A digest remains but its expiry is missing or has passed |
| `inactive` | No QR digest is stored (not issued or revoked) |

An `active` QR status does not mean the table itself is active. The table `is_active` flag is checked separately during QR resolution.

## Troubleshooting

| Symptom | Check |
|---|---|
| Phone cannot open the QR URL | Replace `localhost` in `FRONTEND_BASE_URL` with an address reachable by the phone; check network binding and firewall. |
| QR is shown as expired | Rotate that table's QR and replace the printed copy. |
| Old printed QR no longer resolves after rotation/revocation | This is expected. Download and print the latest QR. |
| QR is valid but the table cannot be entered | Check that the table itself is active; a valid token does not override table deactivation. |
| Print button does not open a dialog | Allow pop-ups for the management site and try again. |
| Newly issued QR uses an unexpected expiry | Check `TABLE_QR_TOKEN_TTL_SECONDS` in the running Backend environment; existing tokens are not retroactively recalculated. |

## Operational safety notes

- Print a separate QR for each table and replace all physical copies after rotation.
- Do not use global revocation as a routine operation; it invalidates every stored QR token and requires reissuing codes.
- QR-only rotation/revocation does not revoke active `TableSession` records. Deactivating a table does revoke its active sessions.
- The QR token identifies the table; a separate `TableSession` establishes the customer's active table context. Customer authentication and checkout authorization remain separate requirements.
- Django Admin can remain available as a trusted technical administration surface, but the normal Manager workflow is the React Management portal.
