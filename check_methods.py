# check_methods.py
from giga_service import giga_service

print("="*60)
print("ДОСТУПНЫЕ МЕТОДЫ GIGA_SERVICE:")
print("="*60)
for method in dir(giga_service):
    if not method.startswith('_') and callable(getattr(giga_service, method)):
        print(f"  • {method}")
print("="*60)

