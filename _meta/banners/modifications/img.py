#!/usr/bin/env python

# Under the CC-BY-SA-4.0, https://creativecommons.org/licenses/by-sa/4.0/

from PIL import Image

from rgba_names import RGBA_NAMES_MAP as COLOURS

def load_image(path):
    with Image.open(path) as src:
        (width, height) = src.size
        pixels = src.load()
    return (pixels, width, height)

def pixel_type_counts(pixels, width, height):
    pixel_type = {}
    for x in range(width):
        for y in range(height):
            pixel_type[pixels[x,y]] = pixel_type.get(pixels[x,y], 0) + 1
    return pixel_type

def pixel_ratios(pixels, width, height, map_rgba_names={'Alpha Black': COLOURS['Alpha Black']},
                 disregard_colours=[COLOURS['Alpha Black'], COLOURS['Alpha White']]):
    pixel_types = pixel_type_counts(pixels, width, height)
    img_size = width*height
    for colour in disregard_colours:
        if colour in pixel_types.keys():
            img_size -= pixel_types.pop(colour)
    for map_to, map_from in map_rgba_names.items():
        if map_from in pixel_types.keys():
            pixel_types[map_to] = pixel_types.pop(map_from)
    for key in pixel_types.keys():
        pixel_types[key] = round(100*pixel_types[key]/img_size, 2)
    return {k: v for k, v in sorted(pixel_types.items(), key=lambda item: item[1], reverse=True)}

def report_pixel_ratios(image_path):
    (img, w, h) = load_image(image_path)
    ratios = pixel_ratios(img, w, h, map_rgba_names=COLOURS)
    for k, v in ratios.items():
        print(f'{k}: {v}')

def how_to_reach_ratios(desired_ratios):
    pass

def recolour_image(path, new_path, recolour_map):
    with Image.open(path) as src:
        (width, height) = src.size
        pixels = src.load()
        for x in range(width):
            for y in range(height):
                if pixels[x,y] in recolour_map.keys():
                    src.putpixel((x, y), recolour_map[pixels[x,y]])
        src.save(new_path)



# While filling in the original image, run this to get a report on the percentage
# of the image that is totally transparent, how much whitespace is left, and
# how close we are to hitting 60:30:10 for the colours we're starting with.
image_path = './_blank.png'
report_pixel_ratios(image_path)

# Recolour the original image's slightly off black to full black.
# image_path = './_blank.png'
# recolour_image(image_path, image_path, {COLOURS['Original off black']: COLOURS['Full Black']})
