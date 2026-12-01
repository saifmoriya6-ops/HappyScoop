# HAPPYSCOOP – Ice Cream E-Commerce (Django)

## Included in this starter
- Public homepage, product catalogue, category filter and product details
- Customer registration/login/logout
- Session-based shopping cart
- Checkout and order creation (Cash on Delivery demo)
- Customer order history
- Staff/admin order dashboard and delivery-person assignment
- Delivery dashboard and delivery status updates
- Product/category/review/order management through Django Admin

## 1. Setup (Windows / VS Code)
1. Install Python 3.13, VS Code and MySQL Server 9.x.
2. Open this folder in VS Code.
3. Open Terminal and run:
   `py -3.13 -m venv .venv`
   `.\.venv\Scripts\activate`
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`.
5. For the easiest first run, keep `DB_ENGINE=sqlite`.
6. Run:
   `python manage.py migrate`
   `python manage.py createsuperuser`
   `python manage.py runserver`
7. Open http://127.0.0.1:8000/
8. Admin: http://127.0.0.1:8000/admin/

## 2. Switch to MySQL
Create the database in MySQL:
`CREATE DATABASE happyscoop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`

In `.env`, set:
`DB_ENGINE=mysql`
`DB_NAME=happyscoop`
`DB_USER=root`
`DB_PASSWORD=your_mysql_password`
`DB_HOST=127.0.0.1`
`DB_PORT=3306`

Then run `python manage.py migrate` again.

## 3. Add sample products
Login to `/admin/`. Create categories first, then products. Upload a product image if desired.
Create delivery-person accounts in Users and set their Profile role to `delivery`.

## 4. Important demo limitations
- Payment is currently Cash on Delivery / demo selection only. It does not collect card details or process real payments.
- Order tracking is status-based, not GPS/live-map tracking.
- Email OTP, SMS OTP, password reset email delivery, refunds, supplier purchasing, invoices, subscriptions, smart recommendations and advanced analytics are not wired up in this starter.
- Configure HTTPS, production database credentials, backups, email, payment gateway and security settings before real public use.

## 5. Deployment
Deploy the Django app to a Python hosting platform (for example Render or PythonAnywhere) with a managed MySQL database. Set environment variables from `.env.example`, install requirements, run migrations, collect static files, create a superuser, and configure the platform's start command:
`gunicorn config.wsgi:application`
Do not upload `.env` or commit SECRET_KEY/passwords to GitHub.


## Railway deployment (MySQL)
1. Push this project to GitHub (never commit `.env`).
2. Create a Railway project from the GitHub repository and add a MySQL service.
3. In the Django service Variables, set `DB_ENGINE=mysql`; map `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` to the MySQL service's `MYSQLDATABASE`, `MYSQLUSER`, `MYSQLPASSWORD`, `MYSQLHOST`, and `MYSQLPORT` variables. Railway reference syntax is `${{MySQL.MYSQLDATABASE}}` etc.; replace `MySQL` with your database service name.
4. Set `DEBUG=False`, a strong `SECRET_KEY`, and `ALLOWED_HOSTS` to your generated Railway hostname. Set `CSRF_TRUSTED_ORIGINS` to `https://your-hostname`.
5. Build command: `pip install -r requirements.txt`
6. Start command: `python manage.py migrate && python manage.py collectstatic --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
7. Generate a public domain in Railway Networking.

Uploaded media files are not automatically persistent on an ephemeral app filesystem. For a real public store, use persistent/object storage for product images and configure Django media serving accordingly.
