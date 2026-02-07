#!/usr/bin/env python3
# Test script to verify model loading

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from models.model_manager import model_manager
    print("✓ ModelManager imported successfully")
    
    # Check if model is loaded
    if model_manager.model is not None:
        print("✓ Model loaded successfully!")
        print(f"Model info: {model_manager.get_model_info()}")
    else:
        print("Model not loaded, trying to load...")
        success = model_manager.load_model()
        if success:
            print("✓ Model loaded successfully!")
            print(f"Model info: {model_manager.get_model_info()}")
        else:
            print("✗ Model loading failed")
            sys.exit(1)
            
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nTest completed successfully!")
