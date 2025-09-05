import os
import django
import sys

# Add the project directory to Python path
sys.path.append('/path/to/your/project')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ml_project.settings')
django.setup()

from django.core.management import execute_from_command_line

# Run migrations
execute_from_command_line(['manage.py', 'makemigrations'])
execute_from_command_line(['manage.py', 'migrate'])

# Create superuser (optional)
# execute_from_command_line(['manage.py', 'createsuperuser'])

print("Database setup completed!")
