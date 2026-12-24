# Public menu demo

Build inside `frontend` with `npm ci` and `VITE_MENU_ONLY=true npm run build`.
Publish only the contents of `dist/`. Omit the flag for the full application.

The Hestia Nginx templates require a domain with TLS enabled. They allow
read-only access to the public catalog and restaurant information through
the Gunicorn socket. The frontend flag alone cannot restrict API access.
Keep the backend off public ports.

The example service assumes a system user named qrfood, a checkout in
`/opt/qrfood`, a Python environment in `venv/` and a private project-root
`.env` readable by qrfood. Set unique secrets, allowed hosts, the HTTPS
frontend URL, PostgreSQL and Redis settings, and disable Django debug mode.
Use a dedicated database. Run migrations before starting the service.
For a fresh demo database use `seed_gaia_roots_menu` and
`seed_restaurant_profile`. Do not run these against live restaurant data.

Check that the menu and individual items load, that management and orders
return 404, and that POST requests to the public menu are denied.

## Optional Django administration

The hosted service uses config.hosted behind Nginx. Use the qradmin
template on a separate HTTPS host in DJANGO_ALLOWED_HOSTS. Install
qr-login.conf in the nginx http context before activating the template.
The shared media directory must exist and be writable by the service.
Collect static files with the hosted settings. Use a scoped staff account
for catalog changes. Keep database and application credentials outside Git.
