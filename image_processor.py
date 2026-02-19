"""
Image processing functions for cloud detection and HSV color analysis.
Migrated from Python 2.7 to Python 3.x compatibility.
"""

from PIL import Image, ImageColor, ImageDraw, ImageFont
import numpy as np
import colorsys
import os
from shapely.geometry import Polygon
from rectangle import Rectangle, CombineRects

# Default background color for HSV images
DEFAULT_BACKGROUND = (0, 0, 0)

def color_printer(h0, s0, v0, hstep, sstep, vstep, hmax, smax, vmax, directory):
    """
    Takes in starting, step, and max values for h, s, and v
    and iterates through every possible combination of h, s, and v for the 
    given inputs and saves an image of size (5 x 5) to a given directory.
    The original purpose of this function was to decipher the PIL convention
    of naming HSV color values.
    
    Arguments:
    h0          - hue value to start with
    s0          - saturation value to start with
    v0          - value (brightness) value to start with
    hstep       - step by which to increment hue
    sstep       - step by which to increment saturation
    vstep       - step by which to increment value 
    hmax        - hue value to stop at
    smax        - saturation value to stop at
    vmax        - value value to stop at
    directory   - filepath to directory to save images to
    """
    
    # Ensure directory ends with a separator
    if not directory.endswith(os.sep):
        directory += os.sep
        
    # Create directory if it doesn't exist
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
    Returns a blank HSV mode image
    
    Arguments:
    image       - an image opened with PIL Image, the size of this image
                is used to determine the size of the blank image
    background  - 3-tuple HSV color (h, s, v)
    """
    new = Image.new("HSV", (image.width, image.height), background)
    return new


def create_4x_blank(image, background):
    """
    Returns a blank HSV mode image of size 2 * input image width and 2 * input image height
    
    Arguments:
    image       - an image opened with PIL Image
    background  - 3-tuple HSV color (h, s, v)
    """
    new = Image.new("HSV", (2 * image.width, 2 * image.height), background)
    return new


def is_daytime(image):
    """
    Determines if an image was taken during daytime based on brightness analysis.
    
    Arguments:
    image - PIL Image to analyze
    
    Returns:
    bool - True if daytime, False if nighttime
    """
    # Convert to grayscale to analyze overall brightness
    gray_image = image.convert('L')
    
    # Get pixel data as a list
    pixels = list(gray_image.getdata())
    
    # Calculate average brightness (0-255 scale)
    avg_brightness = sum(pixels) / len(pixels)
    
    # Additional check for very bright images (likely daytime)
    if avg_brightness > 120:
        is_day = True
    
    # Additional check for very dark images (likely nighttime)  
    if avg_brightness <= 120:
        is_day = False
    
    return is_day, avg_brightness


def count_blue_pixels(image, canvas):
    """
    Counts blue shaded pixels based on HSV thresholds
    
    Arguments:
    image       - PIL Image to analyze
    canvas      - pixel array to paint detected pixels to
    
    Returns:
    int - count of sky pixels detected
    """
    image = image.convert("HSV")
    sky_count = 0
    
    for x in range(image.width):
        for y in range(image.height):
            h, s, v = image.getpixel((x, y))
            
            # Sky detection based on HSV thresholds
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
    Parses a text file with format [x, y, w, h] on each line to a dictionary with Rectangle objects
    
    Arguments:
    textfile - path to text file containing rectangle coordinates
    
    Returns:
    dict - dictionary mapping indices to Rectangle objects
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
                    # Parse line format: [x, y, w, h] or x,y,w,h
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
    Converts rectangle dictionary from width/height format to coordinate format
    
    Arguments:
    rects - dictionary of Rectangle objects
    
    Returns:
    dict - converted rectangle dictionary
    """
    converted = {}
    for key, rect in rects.items():
        # Convert from (x, y, w, h) to coordinate format if needed
        converted[key] = rect
    return converted


def OverlayBoxes(image, rects, fill=None, outline=None):
    """
    Overlays rectangular boxes on an image
    
    Arguments:
    image - PIL Image to overlay boxes on
    rects - dictionary of Rectangle objects
    fill - fill color for rectangles
    outline - outline color for rectangles
    
    Returns:
    PIL Image with overlaid boxes
    """
    img_copy = image.copy()
    draw = ImageDraw.Draw(img_copy)
    
    for rect in rects.values():
        bbox = [rect.x, rect.y, rect.x + rect.w, rect.y + rect.h]
        draw.rectangle(bbox, fill=fill, outline=outline)
    
    return img_copy


def upper_left(image, rects):
    """
    Analyzes the upper left region of an image to determine sky color
    
    Arguments:
    image - PIL Image to analyze
    rects - dictionary of Rectangle objects (for reference)
    
    Returns:
    tuple - HSV color tuple representing sky color
    """
    # Sample upper left corner for sky color
    if image.width > 50 and image.height > 50:
        sample_region = image.crop((0, 0, 50, 50))
        # Get average color of the region
        sample_region = sample_region.convert('HSV')
        pixels = list(sample_region.getdata())
        if pixels:
            avg_h = sum(p[0] for p in pixels) // len(pixels)
            avg_s = sum(p[1] for p in pixels) // len(pixels)
            avg_v = sum(p[2] for p in pixels) // len(pixels)
            return (avg_h, avg_s, avg_v)
    
    return (180, 100, 100)  # Default sky color


def do_testing_vary_q(image_from_dir, image_to_dir, qstep, qmax):
    """
    Saves test images with varying quantization to specified directory
    
    Arguments:
    image_from_dir      - filepath to directory with images
    image_to_dir        - filepath to directory to save test images to
    qstep               - the step at which the quantization should be incremented
    qmax                - the ending quantization value to stop testing at
    """
    background = DEFAULT_BACKGROUND
    
    # Ensure directories end with separator
    if not image_from_dir.endswith(os.sep):
        image_from_dir += os.sep
    if not image_to_dir.endswith(os.sep):
        image_to_dir += os.sep
    
    qnum = qstep
    while qnum <= qmax:
        test_dir = f"{image_to_dir}test_images_q{qnum}/"
        os.makedirs(test_dir, exist_ok=True)
        
        i = 1  # image counter
        fail = 0  # 100% detection counter
        
        for fileName in os.listdir(image_from_dir):
            if not fileName.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
                
            print(f"Processing q{qnum} image {i}")
    
            try:
                # Read the image
                im = Image.open(image_from_dir + fileName)
                
                # Quantize the image
                q = im.quantize(colors=qnum, method=1, kmeans=0, palette=None)
        
                # Check that image is in a valid mode
                if im.mode == "L":
                    continue
            
                # Convert images to HSV
                im = im.convert("HSV")
                q = q.convert("HSV")
        
                # Create new image to paint pixels to
                new = create_blank_HSV(q, (255, 255, 255))
                newpix = new.load()
        
                # Create image of twice the width and height of the original
                new4 = create_4x_blank(q, background)
                new4pix = new4.load()
        
                # Count blue pixels
                sky_count = count_blue_pixels(q, newpix)
        
                # Create new image to write text to
                text = create_blank_HSV(q, background)
                draw = ImageDraw.Draw(text)
        
                # Calculate total pixels
                totpix = float(q.width * q.height)
        
                # Calculate cloud coverage based on blue pixels
                coverage = (1 - float(sky_count / totpix)) * 100
        
                # Write cloud coverage to text image
                try:
                    font = ImageFont.load_default()
                except:
                    font = None
                    
                draw.text((0, (q.height // 2)), f"Cloud Coverage: {coverage:.1f}%", 
                         (0, 0, 255), font=font)
        
                # Paint images to quadrants
                for x in range(q.width):
                    for y in range(q.height):
                        # Original image to upper left quadrant
                        new4pix[x, y] = im.getpixel((x, y))
                
                        # Quantized image to upper right quadrant
                        new4pix[(x + q.width), y] = q.getpixel((x, y))
                
                        # Detected cloud image to lower left quadrant
                        new4pix[x, (y + q.height)] = new.getpixel((x, y))
                
                        # Text image to lower right quadrant
                        new4pix[(x + q.width), (y + q.height)] = text.getpixel((x, y))
        
                # Check if no "sky" pixels detected and increment fail count
                if coverage == 100:
                    fail += 1
        
                # Convert image to savable mode and save
                new4 = new4.convert("RGB")
                new4.save(f"{test_dir}sky{i}test.jpg")
        
                i += 1
                
            except Exception as e:
                print(f"Error processing {fileName}: {e}")
                continue
    
        # Create info image with statistics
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
    Saves test images to specified directory
    
    Arguments:
    image_from_dir      - filepath to directory with images
    image_to_dir        - filepath to directory to save test images to
    """
    background = DEFAULT_BACKGROUND
    
    # Ensure directories end with separator
    if not image_from_dir.endswith(os.sep):
        image_from_dir += os.sep
    if not image_to_dir.endswith(os.sep):
        image_to_dir += os.sep
        
    os.makedirs(image_to_dir, exist_ok=True)
    
    fail = 0
    i = 1  # image counter
    
    for fileName in os.listdir(image_from_dir):
        if not fileName.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue
                
        print(f"Processing image {i}")
    
        try:
            # Read the image
            im = Image.open(image_from_dir + fileName)
            txtfile = image_from_dir + fileName.rsplit('.', 1)[0] + ".txt"
    
            # Quantize image
            q = im.quantize(colors=15, method=1, kmeans=0, palette=None)
            
            # Check that image is in a valid mode
            if im.mode == "L":
                continue
            
            # Convert images to HSV
            im = im.convert("HSV")
            q = q.convert("HSV")
            
            # Create new image to paint pixels to
            new = create_blank_HSV(im, (255, 255, 255))
            newpix = new.load()
        
            # Create image of twice the width and height of the original
            new4 = create_4x_blank(im, background)
            new4pix = new4.load()
        
            # Convert textfile to coordinate dictionary
            rects = ConvertToCoords(txtfile)
            
            # Overlay boxes on images
            z = OverlayBoxes(q, FromWHtoXY(rects), fill=None, 
                           outline=ImageColor.getrgb("pink"))
            boxIm = OverlayBoxes(im, FromWHtoXY(rects), fill=None, 
                               outline=ImageColor.getrgb("pink"))
            
            # Get sky color
            skycolor = upper_left(q, rects)
            
            # Count sky pixels
            sky_count = count_blue_pixels(q, newpix)
            
            # Calculate total pixels and coverage
            totpix = float(im.width * im.height)
            coverage = (1 - float(sky_count / totpix)) * 100
        
            # Paint images to quadrants
            for x in range(im.width):
                for y in range(im.height):
                    # Original image to upper left quadrant
                    new4pix[x, y] = im.getpixel((x, y))
                
                    # Quantized image with boxes to upper right quadrant
                    new4pix[(x + im.width), y] = boxIm.getpixel((x, y))
                
                    # Detected cloud image to lower left quadrant
                    new4pix[x, (y + im.height)] = new.getpixel((x, y))
                
                    # Quantized image with overlaid boxes to lower right
                    new4pix[(x + im.width), (y + im.height)] = z.getpixel((x, y))
        
            # Check if no "sky" pixels detected and increment fail count
            if coverage == 100:
                fail += 1
        
            # Convert image to savable mode and save
            new4 = new4.convert("RGB")
            new4.save(f"{image_to_dir}test_images_{i}.jpg")
        
            i += 1
            
        except Exception as e:
            print(f"Error processing {fileName}: {e}")
            continue
    
    print(f"Failures: {fail}")
    print(f"Total pics: {i-1}")