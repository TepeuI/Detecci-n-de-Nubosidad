"""
Main application for cloud detection and image processing.
Demonstrates usage of the migrated Python 3 image processing functions.
"""

import os
from image_processor import (
    color_printer, do_testing, do_testing_vary_q, 
    ConvertToCoords, count_blue_pixels, create_blank_HSV
)
from rectangle import Rectangle, CombineRects
from PIL import Image


def demo_color_printer():
    """Demonstrate the color_printer function with sample HSV values."""
    print("Running color printer demo...")
    output_dir = "./color_samples/"
    
    # Create a small sample of HSV colors
    color_printer(
        h0=0, s0=100, v0=100,      # Starting values
        hstep=60, sstep=50, vstep=50,  # Step sizes
        hmax=180, smax=200, vmax=200,  # Maximum values
        directory=output_dir
    )
    print(f"Color samples saved to {output_dir}")


def demo_rectangle_operations():
    """Demonstrate Rectangle class operations."""
    print("\nRunning rectangle operations demo...")
    
    # Create some test rectangles
    rect1 = Rectangle(10, 10, 50, 30)
    rect2 = Rectangle(40, 25, 40, 35)
    rect3 = Rectangle(100, 100, 20, 20)
    
    print(f"Rectangle 1: {rect1}")
    print(f"Rectangle 2: {rect2}")
    print(f"Rectangle 3: {rect3}")
    
    # Test intersection
    intersection = rect1.GetIntersection(rect2)
    if intersection:
        print(f"Intersection of rect1 and rect2: {intersection}")
        print(f"Intersection area: {intersection.GetArea()}")
    else:
        print("No intersection between rect1 and rect2")
    
    # Test containment
    print(f"Rect1 contains point (15, 15): {rect1.Contains(15, 15)}")
    print(f"Rect1 contains point (5, 5): {rect1.Contains(5, 5)}")
    
    # Test rectangle combination
    rectangles = [rect1, rect2, rect3]
    combined = CombineRects(rectangles, 0.3)  # 30% overlap threshold
    print(f"Original rectangles: {len(rectangles)}")
    print(f"After combination: {len(combined)}")
    for i, rect in enumerate(combined):
        print(f"Combined rectangle {i+1}: {rect}")


def demo_image_processing():
    """Demonstrate image processing functions with a test image."""
    print("\nRunning image processing demo...")
    
    # Create a test image
    test_image = Image.new('RGB', (100, 100), color='lightblue')
    test_image.save('./test_image.jpg')
    print("Created test image: test_image.jpg")
    
    # Convert to HSV and create blank images
    hsv_image = test_image.convert('HSV')
    blank = create_blank_HSV(hsv_image, (180, 255, 255))
    
    print(f"Original image size: {test_image.size}")
    print(f"HSV image mode: {hsv_image.mode}")
    print(f"Blank image size: {blank.size}")
    
    # Count blue pixels (sky detection)
    canvas = blank.load()
    blue_count = count_blue_pixels(hsv_image, canvas)
    total_pixels = hsv_image.width * hsv_image.height
    coverage = (1 - blue_count / total_pixels) * 100
    
    print(f"Blue pixels detected: {blue_count}")
    print(f"Total pixels: {total_pixels}")
    print(f"Cloud coverage: {coverage:.1f}%")


def main():
    """Main function to run all demonstrations."""
    print("Cloud Detection and Image Processing - Python 3 Migration Demo")
    print("=" * 60)
    
    try:
        # Run demonstrations
        demo_rectangle_operations()
        demo_image_processing()
        
        # Uncomment to run color printer demo (generates many small images)
        # demo_color_printer()
        
        print("\n" + "=" * 60)
        print("All demos completed successfully!")
        print("The Python 2.7 code has been successfully migrated to Python 3.x")
        
    except Exception as e:
        print(f"Error during demonstration: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()