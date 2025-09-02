import sys

print("--- Environment Debug ---")
print(f"Python Executable: {sys.executable}")
print("\nPython Path:")
for p in sys.path:
    print(p)
print("\n--- Package Import Test ---")
try:
    import pandas
    print("✅ Successfully imported pandas")
except ImportError as e:
    print(f"❌ Failed to import pandas: {e}")

try:
    import fastapi
    print("✅ Successfully imported fastapi")
except ImportError as e:
    print(f"❌ Failed to import fastapi: {e}")

try:
    import pytest
    print("✅ Successfully imported pytest")
except ImportError as e:
    print(f"❌ Failed to import pytest: {e}")
