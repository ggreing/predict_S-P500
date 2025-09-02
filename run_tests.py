import pytest
import sys

if __name__ == "__main__":
    # Add the current directory to the path to find the 'app' module
    sys.path.insert(0, ".")
    # Run pytest
    sys.exit(pytest.main())
