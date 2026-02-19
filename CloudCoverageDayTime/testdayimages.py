import os
from PIL import Image
from day_images_proccessor_functions import count_blue_pixels, create_blank_HSV, create_4x_blank, is_daytime
from rectangle import Rectangle
import glob
from datetime import datetime
import time 

def test_single_image(image_path, output_dir="./output/"):
    """
    Prueba de detección de nubes en un directorio para varias imagenes y creación de visualización de resultados.

    Argumentos:
    image_path - ruta del archivo de imagen
    output_dir - directorio para guardar los resultados
    """
    
    # Crear el directorio de salida si no existe
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Procesando imagen: {image_path}")
    
    try:
        # Cargar la imagen original
        original_image = Image.open(image_path)
        print(f"Imagen cargada correctamente - Tamaño: {original_image.size}")
        print(f"Modo de la imagen: {original_image.mode}")
        
        # Verificar si la imagen es de día o de noche
        daytime_detected, avg_brightness = is_daytime(original_image)
        # print(f"Brillo promedio: {avg_brightness:.2f}")
        print(f"Detección de día: {'Día' if daytime_detected else 'Noche'}")
        
        # Si es de noche, salir del análisis
        if not daytime_detected:
            print("Imagen nocturna detectada - omitiendo análisis de nubes")
            print("Resultado: //")
            return "//"
        
        # Convertir a HSV para el análisis (solo si es de día)
        hsv_image = original_image.convert('HSV')
        
        # Crear lienzo blanco para visualización de detección
        detection_canvas = create_blank_HSV(hsv_image, (255, 255, 255))
        canvas_pixels = detection_canvas.load()
        
        # Ejecutar la detección de nubes (cuenta píxeles del cielo)
        sky_pixel_count = count_blue_pixels(hsv_image, canvas_pixels)
        total_pixels = hsv_image.width * hsv_image.height
        cloud_coverage = (1 - sky_pixel_count / total_pixels) * 100
        
        # Crear imagen final con 4 cuadrantes para comparación visual
        output_image = create_4x_blank(original_image, (0, 0, 0))
        output_pixels = output_image.load()
        
        # Llenar cada cuadrante de la imagen compuesta
        for x in range(original_image.width):
            for y in range(original_image.height):
                # Arriba izquierda: Imagen original
                output_pixels[x, y] = original_image.getpixel((x, y))
                
                # Arriba derecha: Versión HSV
                #output_pixels[x + original_image.width, y] = hsv_image.getpixel((x, y))
                
                # Abajo izquierda: Resultado de detección de nubes
                output_pixels[x, y + original_image.height] = detection_canvas.getpixel((x, y))
                
                # Abajo derecha: Imagen original (otra vez para comparación)
                #output_pixels[x + original_image.width, y + original_image.height] = original_image.getpixel((x, y))
        
        # Guardar la imagen final compuesta
        output_filename = os.path.join(output_dir, "cloud_analysis_result.jpg")
        output_image = output_image.convert("RGB")
        output_image.save(output_filename)
        
        # Mostrar resultados en consola
        print(f"\nResultados de Detección de Nubes:")
        print(f"- Píxeles del cielo detectados: {sky_pixel_count}")
        print(f"- Total de píxeles: {total_pixels}")
        print(f"- Cobertura de nubes: {cloud_coverage:.1f}%")
        print(f"- Resultado guardado en: {output_filename}")
        
        # Guardar imágenes individuales para análisis detallado
        original_image.save(os.path.join(output_dir, "1_original.jpg"))
        hsv_image.convert("RGB").save(os.path.join(output_dir, "2_hsv_converted.jpg"))
        detection_canvas.convert("RGB").save(os.path.join(output_dir, "3_cloud_detection.jpg"))
        
        print(f"\nImágenes individuales guardadas en: {output_dir}")
        
        return cloud_coverage
        
    except Exception as e:
        print(f"Error al procesar la imagen: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Nombre del archivo txt donde se almacenaran los resultados
    txt = "Cloud_Coverage.txt"
    
    # Verificar si ya existe el archivo txt 
    if os.path.exists(txt):
        print("CLOUD-COVERAGE.TXT YA EXISTE")
    else:
        print("CREANDO CLOUD_COVERAGE.TXT")
        with open(txt, "w", encoding="utf-8") as f:
            f.write("Fecha\t\t\tCobertura de Nubes (%)\t\tDirectorio de Origen\n")
        
    # Directorio donde están las imágenes
    images_directory = r"C:\Users\pedro\OneDrive\Escritorio\Prueba"
    
    # Lista de imágenes .jpg en el directorio
    image_list_files = glob.glob(os.path.join(images_directory, "*.jpg"))

# Ejecutar prueba para cada imagen en la lista
for i in range(len(image_list_files)):
    image_path = image_list_files[i]

    print("Prueba de Detección de Nubes - Análisis de Imagenes en directorio")
    print("=" * 50)

    # Iniciar temporizador
    start_time = time.time()

    result = test_single_image(image_path)

    # Calcular duración del procesamiento
    duration = time.time() - start_time
    print(f"Tiempo de procesamiento: {duration:.2f} segundos")

    # condicional para resultados en caso de dia, noche o algun error
    if result == "//":
        print("\n" + "=" * 50)
        print("Prueba finalizada - Imagen nocturna detectada")
        print("Resultado: //")
        # Guardar resultado en el archivo TXT
        with open(txt, "a", encoding="utf-8") as f:
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{fecha_actual}\t//\t\t\t\t{image_path}\n")

    elif result is not None:
        print("\n" + "=" * 50)
        print("¡Prueba completada exitosamente!")
        print(f"La imagen tiene {result:.1f}% de cobertura de nubes")
        # Guardar resultado en el archivo TXT
        with open(txt, "a", encoding="utf-8") as f:
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{fecha_actual}\t{result:.1f}%\t\t\t\t{image_path}\n")

    else:
        print("Prueba fallida - verifica la ruta o formato de la imagen")
        # Guardar error en el archivo TXT
        with open(txt, "a", encoding="utf-8") as f:
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{fecha_actual}\tError al procesar imagen\n")
