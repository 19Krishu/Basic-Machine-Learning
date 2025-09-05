import os
import subprocess
import sys

def install_basic_packages():
    """Install only essential packages first"""
    basic_packages = [
        'Django==4.2.7',
        'pandas==2.1.3',
        'numpy==1.24.3',
        'scikit-learn==1.3.2',
    ]
    
    print("Installing basic packages...")
    for package in basic_packages:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    
    print("Basic packages installed successfully!")

def setup_django_basic():
    """Setup Django project with basic configuration"""
    print("Setting up Django project...")
    
    # Make migrations
    os.system('python manage.py makemigrations ml_app')
    
    # Run migrations
    os.system('python manage.py migrate')
    
    print("Django basic setup completed!")

if __name__ == '__main__':
    try:
        install_basic_packages()
        setup_django_basic()
        print("\n" + "="*50)
        print("BASIC SETUP COMPLETED SUCCESSFULLY!")
        print("="*50)
        print("Next steps:")
        print("1. Test: python manage.py runserver")
        print("2. Install remaining packages later if needed")
    except Exception as e:
        print(f"Error during setup: {e}")
