"""
Funciones de procesamiento de imagen para detección de nubes y análisis de color HSV.
Migrado de Python 2.7 a compatibilidad con Python 3.x.
"""

from PIL import Image, ImageColor, ImageDraw, ImageFont
import numpy as np
import colorsys
import os
from shapely.geometry import Polygon
from rectangle import Rectangle, CombineRects

# Color de fondo por defecto para imágenes HSV
DEFAULT_BACKGROUND = (0, 0, 0)

def color_printer(h0, s0, v0, hstep, sstep, vstep, hmax, smax, vmax, directory):
    """
    Genera imágenes pequeñas con diferentes combinaciones de valores HSV 
    y las guarda en un directorio para estudiar cómo PIL representa los colores HSV.
    """

    if not directory.endswith(os.sep):
        directory += os.sep
    os.makedirs(directory, exist_ok=True)

    h = h0
    while h <= hmax:
        v = v0
        while v <= vmax:
            s = s0
            while s <= smax:
                test = Image.new("HSV", (5, 5), (int(h), int(s), int(v)))
                test = test.convert("RGB")
                filename = f"h{h}s{s}v{v}.jpg"
                test.save(directory + filename)
                print(f"Processing image: H:{h} S:{s} V:{v}")
                s += sstep
            v += vstep
        h += hstep

def create_blank_HSV(image, background):
    """
    Crea una imagen HSV en blanco del mismo tamaño que la imagen de entrada.
    """
    new = Image.new("HSV", (image.width, image.height), background)
    return new

def create_4x_blank(image, background):
    """
    Crea una imagen HSV en blanco de 2 veces el ancho y 2 veces la altura de la imagen original.
    """
    new = Image.new("HSV", (2 * image.width, 2 * image.height), background)
    return new

def is_daytime(image):
    """
    Determina si una imagen fue tomada de día o de noche basado en su brillo promedio.
    """
    gray_image = image.convert('L')
    pixels = list(gray_image.getdata())
    avg_brightness = sum(pixels) / len(pixels)

    # Si el brillo promedio es mayor que 45, se considera de día
    if avg_brightness > 45:
        is_day = True
    if avg_brightness <= 45:
        is_day = False

    return is_day, avg_brightness

def count_blue_pixels(image, canvas):
    """
    Cuenta los píxeles con tonalidades azules (cielo) en una imagen en HSV,
    basándose en umbrales definidos, y los pinta en el lienzo de salida.
    """
    image = image.convert("HSV")
    sky_count = 0

    for x in range(image.width):
        for y in range(image.height):
            h, s, v = image.getpixel((x, y))

            # Detecta cielo basándose en el valor de H (matiz) y la suma S+V
            if ((h >= 120 and h < 125 and (s + v > 250)) or
                (h >= 125 and h < 130 and (s + v > 255)) or
                (h >= 130 and h < 135 and (s + v > 270)) or
                (h >= 135 and h < 140 and (s + v > 275)) or
                (h >= 140 and h < 145 and (s + v > 280)) or
                (h >= 145 and h < 150 and (s + v > 285)) or
                (h >= 150 and h < 155 and (s + v > 305)) or
                (h >= 155 and h < 160 and (s + v > 310)) or
                (h >= 160 and h < 165 and (s + v > 325)) or
                (h >= 165 and h < 170 and (s + v > 330)) or
                (h >= 170 and h < 175 and (s + v > 335)) or
                (h >= 175 and h < 180 and (s + v > 340))):
                
                canvas[x, y] = image.getpixel((x, y))
                sky_count += 1

    return sky_count

def ConvertToCoords(textfile):
    """
    Convierte un archivo de texto con coordenadas [x, y, w, h] en objetos Rectangle.
    """
    rects = {}

    if not os.path.exists(textfile):
        print(f"Warning: Text file {textfile} does not exist")
        return rects

    try:
        with open(textfile, 'r') as f:
            i = 0
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    coords = line.replace('[', '').replace(']', '').split(',')
                    if len(coords) >= 4:
                        x, y, w, h = map(int, coords[:4])
                        rects[i] = Rectangle(x, y, w, h)
                        i += 1
    except Exception as e:
        print(f"Error parsing text file {textfile}: {e}")

    return rects

def FromWHtoXY(rects):
    """
    (Placeholder) Devuelve los mismos rectángulos, útil si se requieren otras conversiones.
    """
    converted = {}
    for key, rect in rects.items():
        converted[key] = rect
    return converted

def OverlayBoxes(image, rects, fill=None, outline=None):
    """
    Dibuja rectángulos sobre una imagen usando coordenadas dadas.
    """
    img_copy = image.copy()
    draw = ImageDraw.Draw(img_copy)

    for rect in rects.values():
        bbox = [rect.x, rect.y, rect.x + rect.w, rect.y + rect.h]
        draw.rectangle(bbox, fill=fill, outline=outline)

    return img_copy

def upper_left(image, rects):
    """
    Analiza la esquina superior izquierda para determinar el color promedio del cielo.
    """
    if image.width > 50 and image.height > 50:
        sample_region = image.crop((0, 0, 50, 50))
        sample_region = sample_region.convert('HSV')
        pixels = list(sample_region.getdata())
        if pixels:
            avg_h = sum(p[0] for p in pixels) // len(pixels)
            avg_s = sum(p[1] for p in pixels) // len(pixels)
            avg_v = sum(p[2] for p in pixels) // len(pixels)
            return (avg_h, avg_s, avg_v)

    return (180, 100, 100)  # Valor predeterminado

def do_testing_vary_q(image_from_dir, image_to_dir, qstep, qmax):
    """
    Realiza pruebas variando el valor de cuantización (reducción de colores) y guarda los resultados.
    """
    background = DEFAULT_BACKGROUND

    if not image_from_dir.endswith(os.sep):
        image_from_dir += os.sep
    if not image_to_dir.endswith(os.sep):
        image_to_dir += os.sep

    qnum = qstep
    while qnum <= qmax:
        test_dir = f"{image_to_dir}test_images_q{qnum}/"
        os.makedirs(test_dir, exist_ok=True)

        i = 1
        fail = 0

        for fileName in os.listdir(image_from_dir):
            if not fileName.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue

            print(f"Processing q{qnum} image {i}")

            try:
                im = Image.open(image_from_dir + fileName)
                q = im.quantize(colors=qnum, method=1, kmeans=0, palette=None)

                if im.mode == "L":
                    continue

                im = im.convert("HSV")
                q = q.convert("HSV")

                new = create_blank_HSV(q, (255, 255, 255))
                newpix = new.load()

                new4 = create_4x_blank(q, background)
                new4pix = new4.load()

                sky_count = count_blue_pixels(q, newpix)

                text = create_blank_HSV(q, background)
                draw = ImageDraw.Draw(text)

                totpix = float(q.width * q.height)
                coverage = (1 - float(sky_count / totpix)) * 100

                try:
                    font = ImageFont.load_default()
                except:
                    font = None

                draw.text((0, (q.height // 2)), f"Cloud Coverage: {coverage:.1f}%", 
                          (0, 0, 255), font=font)

                for x in range(q.width):
                    for y in range(q.height):
                        new4pix[x, y] = im.getpixel((x, y))
                        new4pix[(x + q.width), y] = q.getpixel((x, y))
                        new4pix[x, (y + q.height)] = new.getpixel((x, y))
                        new4pix[(x + q.width), (y + q.height)] = text.getpixel((x, y))

                if coverage == 100:
                    fail += 1

                new4 = new4.convert("RGB")
                new4.save(f"{test_dir}sky{i}test.jpg")

                i += 1

            except Exception as e:
                print(f"Error processing {fileName}: {e}")
                continue

        try:
            info_text = create_blank_HSV(q, background)
            draw = ImageDraw.Draw(info_text)
            draw.text((0, (q.height // 2)), f"100% count: {fail}\nTotal pics: {i-1}", 
                      (0, 0, 255), font=font)
            info_text = info_text.convert("RGB")
            info_text.save(f"{test_dir}info.jpg")
        except:
            pass

        print(f"Processing q{qnum} complete.")
        print(f"Failures: {fail}")
        print(f"Total pics: {i-1}")

        qnum += qstep

def do_testing(image_from_dir, image_to_dir):
    """
    Realiza pruebas con imágenes en un directorio y guarda los resultados sin variar cuantización.
    """
    background = DEFAULT_BACKGROUND

    if not image_from_dir.endswith(os.sep):
        image_from_dir += os.sep
    if not image_to_dir.endswith(os.sep):
        image_to_dir += os.sep

    os.makedirs(image_to_dir, exist_ok=True)

    fail = 0
    i = 1

    for fileName in os.listdir(image_from_dir):
        if not fileName.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue

        print(f"Processing image {i}")

        try:
            im = Image.open(image_from_dir + fileName)
            txtfile = image_from_dir + fileName.rsplit('.', 1)[0] + ".txt"

            q = im.quantize(colors=15, method=1, kmeans=0, palette=None)

            if im.mode == "L":
                continue

            im = im.convert("HSV")
            q = q.convert("HSV")

            new = create_blank_HSV(im, (255, 255, 255))
            newpix = new.load()

            new4 = create_4x_blank(im, background)
            new4pix = new4.load()

            rects = ConvertToCoords(txtfile)

            z = OverlayBoxes(q, FromWHtoXY(rects), fill=None, 
                             outline=ImageColor.getrgb("pink"))
            boxIm = OverlayBoxes(im, FromWHtoXY(rects), fill=None, 
                                 outline=ImageColor.getrgb("pink"))

            skycolor = upper_left(q, rects)

            sky_count = count_blue_pixels(q, newpix)

            totpix = float(im.width * im.height)
            coverage = (1 - float(sky_count / totpix)) * 100

            for x in range(im.width):
                for y in range(im.height):
                    new4pix[x, y] = im.getpixel((x, y))
                    new4pix[(x + im.width), y] = boxIm.getpixel((x, y))
                    new4pix[x, (y + im.height)] = new.getpixel((x, y))
                    new4pix[(x + im.width), (y + im.height)] = z.getpixel((x, y))

            if coverage == 100:
                fail += 1

            new4 = new4.convert("RGB")
            new4.save(f"{image_to_dir}test_images_{i}.jpg")

            i += 1

        except Exception as e:
            print(f"Error processing {fileName}: {e}")
            continue

    print(f"Failures: {fail}")
    print(f"Total pics: {i-1}")
