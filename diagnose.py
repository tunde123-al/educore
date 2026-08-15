import os
import sys
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.getcwd())

try:
    django.setup()
    from django.apps import apps
    
    print("All app configs:")
    all_labels = []
    for app in apps.get_app_configs():
        label = app.label
        name = app.name
        all_labels.append(label)
        print(f"  {label}: {name}")
    
    # Check for duplicates
    from collections import Counter
    duplicates = [item for item, count in Counter(all_labels).items() if count > 1]
    if duplicates:
        print(f"\nDUPLICATES FOUND: {duplicates}")
    else:
        print("\nNo duplicates found!")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()