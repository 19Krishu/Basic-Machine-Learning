import os
import subprocess
import sys

def install_requirements():
    """Install all required packages"""
    requirements = [
        'Django==4.2.7',
        'pandas==2.1.3',
        'numpy==1.24.3',
        'scikit-learn==1.3.2',
        'xgboost==2.0.2',
        'matplotlib==3.8.2',
        'seaborn==0.13.0',
        'openpyxl==3.1.2',
        'plotly==5.17.0',
        'django-crispy-forms==2.1',
        'crispy-bootstrap5==0.7'
    ]
    
    print("Installing required packages...")
    for package in requirements:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    
    print("All packages installed successfully!")

def setup_django():
    """Setup Django project"""
    print("Setting up Django project...")
    
    # Make migrations
    os.system('python manage.py makemigrations ml_app')
    
    # Run migrations
    os.system('python manage.py migrate')
    
    print("Django setup completed!")

if __name__ == '__main__':
    try:
        install_requirements()
        setup_django()
        print("\n" + "="*50)
        print("PROJECT SETUP COMPLETED SUCCESSFULLY!")
        print("="*50)
        print("Next steps:")
        print("1. Create superuser: python manage.py createsuperuser")
        print("2. Start server: python manage.py runserver")
    except Exception as e:
        print(f"Error during setup: {e}")
