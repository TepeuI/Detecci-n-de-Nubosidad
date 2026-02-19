"""
Test script for processing a single image with the migrated cloud detection code.
"""

import os
from PIL import Image
from image_processor import count_blue_pixels, create_blank_HSV, create_4x_blank, is_daytime
from rectangle import Rectangle

def test_single_image(image_path, output_dir="./output/"):
    """
    Test cloud detection on a single image and create output visualization.
    
    Arguments:
    image_path - path to your image file
    output_dir - directory to save results
    """
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Processing image: {image_path}")
    
    try:
        # Load and process the image
        original_image = Image.open(image_path)
        print(f"Image loaded successfully - Size: {original_image.size}")
        print(f"Image mode: {original_image.mode}")
        

        # Check if image is daytime or nighttime
        daytime_detected, avg_brightness = is_daytime(original_image)
          #Average Brightness and ratio values
          #print(f"Average Brightness: {avg_brightness:.2f}")
        print(f"Daytime detection: {'Daytime' if daytime_detected else 'Nighttime'}")
        # If nighttime, return early with "//" result
        if not daytime_detected:
            print("Nighttime image detected - skipping cloud analysis")
            print("Result: //")
            return "//"
        
        # Convert to HSV for analysis (only for daytime images)
        hsv_image = original_image.convert('HSV')
        
        # Create canvas for cloud detection visualization
        detection_canvas = create_blank_HSV(hsv_image, (255, 255, 255))
        canvas_pixels = detection_canvas.load()
        
        # Perform cloud detection
        sky_pixel_count = count_blue_pixels(hsv_image, canvas_pixels)
        total_pixels = hsv_image.width * hsv_image.height
        cloud_coverage = (1 - sky_pixel_count / total_pixels) * 100
        
        # Create 4-quadrant output image
        output_image = create_4x_blank(original_image, (0, 0, 0))
        output_pixels = output_image.load()
        
        # Fill quadrants
        for x in range(original_image.width):
            for y in range(original_image.height):
                # Top-left: Original image
                output_pixels[x, y] = original_image.getpixel((x, y))
                
                # Top-right: HSV version
                output_pixels[x + original_image.width, y] = hsv_image.getpixel((x, y))
                
                # Bottom-left: Cloud detection results
                output_pixels[x, y + original_image.height] = detection_canvas.getpixel((x, y))
                
                # Bottom-right: Original image (for comparison)
                output_pixels[x + original_image.width, y + original_image.height] = original_image.getpixel((x, y))
        
        # Save results
        output_filename = os.path.join(output_dir, "cloud_analysis_result.jpg")
        output_image = output_image.convert("RGB")
        output_image.save(output_filename)
        
        # Print results
        print(f"\nCloud Detection Results:")
        print(f"- Sky pixels detected: {sky_pixel_count}")
        print(f"- Total pixels: {total_pixels}")
        print(f"- Cloud coverage: {cloud_coverage:.1f}%")
        print(f"- Analysis saved to: {output_filename}")
        
        # Save individual images for detailed view
        original_image.save(os.path.join(output_dir, "1_original.jpg"))
        hsv_image.convert("RGB").save(os.path.join(output_dir, "2_hsv_converted.jpg"))
        detection_canvas.convert("RGB").save(os.path.join(output_dir, "3_cloud_detection.jpg"))
        
        print(f"\nIndividual analysis images saved to: {output_dir}")
        
        return cloud_coverage
        
    except Exception as e:
        print(f"Error processing image: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Test with your specific image
    image_path = r"C:\Users\pedro\OneDrive\Escritorio\Prueba\image7.jpg"
    
    print("Cloud Detection Test - Single Image Analysis")
    print("=" * 50)
    
    result = test_single_image(image_path)
    
    if result == "//":
        print("\n" + "=" * 50)
        print("Test completed - Nighttime image detected")
        print("Result: // (No cloud analysis for nighttime images)")
    elif result is not None:
        print("\n" + "=" * 50)
        print("Test completed successfully!")
        print(f"Your image has {result:.1f}% cloud coverage")
    else:
        print("Test failed - please check the image path and format")