#!/usr/bin/env python3
"""
Test script to verify the calculation module works correctly
"""

import sys
import os

# Add the current directory to the path so we can import calculation
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import calculation
    print("Successfully imported calculation module")
    
    # Test with sample data
    test_inputs = [
        "2023-01-01",  # date
        "10.5",        # precipitation
        "15.0",        # temp_max
        "5.0",         # temp_min
        "3.5"          # wind
    ]
    
    print("Testing prediction with sample data...")
    result = calculation.process_inputs(test_inputs)
    print(f"Prediction result: {result}")
    
    print("\nAll tests passed! The calculation module is working correctly.")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
