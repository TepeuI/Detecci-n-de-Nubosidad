"""
Test script for processing a single image with the migrated cloud detection code.
"""

import os
from PIL import Image
from image_processor import count_blue_pixels, create_blank_HSV, create_4x_blank, is_daytime
from rectangle import Rectangle
import glob
from datetime import datetime
import time 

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
    #Creación Archivo TXT
    txt="Cloud_Coverage.txt"
    if os.path.exists(txt):
        print("CLOUD-COVERAGE.TXT YA EXISTE")
    else:
        print("CREANDO CLOUD_COVERAGE.TXT")
        with open(txt, "w", encoding="utf-8") as f:
            f.write("Fecha\t\t\tCobertura de Nubes (%)\t\tDirectorio de Origen\t\t\tTiempo de procesamiento\n")
        
        
    #directorio de las imagenes y el tipo
    images_directory = r"C:\Users\pedro\OneDrive\Escritorio\Fotos_2025"
    #lista con las imagenes
    image_list_files = glob.glob(os.path.join(images_directory, "*.jpg"))

   # Prueba con las imágenes de la lista
for i in range(len(image_list_files)):
    image_path = image_list_files[i]

    print("Cloud Detection Test - Single Image Analysis")
    print("=" * 50)

    # Inicia el temporizador
    start_time = time.time()

    result = test_single_image(image_path)

    # Calcula duración
    duration = time.time() - start_time
    print(f"Tiempo de procesamiento: {duration:.2f} segundos")

    if result == "//":
        print("\n" + "=" * 50)
        print("Test completed - Nighttime image detected")
        print("Result: //")
        # TXT
        #with open(txt, "a", encoding="utf-8") as f:
            #fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            #f.write(f"{fecha_actual}\t//\t\t\t\t{image_path}\n")

    elif result is not None:
        print("\n" + "=" * 50)
        print("Test completed successfully!")
        print(f"Your image has {result:.1f}% cloud coverage")
        # TXT
        with open(txt, "a", encoding="utf-8") as f:
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{fecha_actual}\t{result:.1f}%\t\t\t\t{image_path}\t\t\t\t{duration}\n")

    else:
        print("Test failed - please check the image path and format")
        # TXT
        with open(txt, "a", encoding="utf-8") as f:
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{fecha_actual}\tError al procesar imagen\n")
   

   