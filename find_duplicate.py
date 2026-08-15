import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.getcwd())

try:
    django.setup()
except Exception as e:
    print(f"Error during setup: {e}")
    
    # Try to get the app registry
    from django.apps import apps
    print("\nApps registered before error:")
    for app in apps.get_app_configs():
        print(f"  {app.label}: {app.name}")
    
    # Check for duplicates
    from collections import Counter
    labels = [app.label for app in apps.get_app_configs()]
    duplicates = [item for item, count in Counter(labels).items() if count > 1]
    if duplicates:
        print(f"\nDUPLICATES: {duplicates}")
        
        # Show all apps with duplicate label
        for label in duplicates:
            print(f"\nApps with label '{label}':")
            for app in apps.get_app_configs():
                if app.label == label:
                    print(f"  - {app.name} (from {app.path})")