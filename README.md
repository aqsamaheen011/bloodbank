# Bloodbank

A Django-based web application for bloodbank management.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation

1. Clone the repository or navigate to the project directory.

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Run database migrations:
   ```
   python manage.py migrate
   ```

## Email Configuration

To enable email notifications (e.g., for blood requests), configure the email settings in `bloodbank/settings.py`:

- Set `EMAIL_HOST_USER` to your email address.
- Set `EMAIL_HOST_PASSWORD` to your email password or app password.
- For Gmail, use app password and enable 2FA.

## Running the Application

To start the development server:
```
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`.

## Usage

- Access the admin panel at `http://127.0.0.1:8000/admin/` (create a superuser with `python manage.py createsuperuser` if needed).
- Customize models and views in the `bloodbank` app directory.

## Troubleshooting

- **Port already in use**: If port 8000 is busy, specify a different port:
  ```
  python manage.py runserver 8001
  ```

- **Database issues**: Ensure migrations are applied. If problems persist, delete `db.sqlite3` and re-run migrations.

- **Permission errors**: Make sure you have write permissions in the project directory.

- **Module not found**: Ensure all dependencies are installed correctly.

For more Django-specific issues, refer to the [Django documentation](https://docs.djangoproject.com/).

## Development

- To create a new Django app: `python manage.py startapp <app_name>`
- To make migrations after model changes: `python manage.py makemigrations`
- To run tests: `python manage.py test`

## License

This project is open-source. Modify and distribute as needed.