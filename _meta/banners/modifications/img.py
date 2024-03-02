#!/usr/bin/env python

from PIL import Image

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

def pixel_ratios(pixels, width, height, map_rgba_names={'Alpha Black': (0, 0, 0, 0)}, disregard_alpha_black=True):
    pixel_types = pixel_type_counts(pixels, width, height)
    img_size = width*height
    if disregard_alpha_black and (0, 0, 0, 0) in pixel_types.keys():
        img_size -= pixel_types.pop((0, 0, 0, 0))
    for map_to, map_from in map_rgba_names.items():
        if map_from in pixel_types.keys():
            pixel_types[map_to] = pixel_types.pop(map_from)
    for key in pixel_types.keys():
        pixel_types[key] = round(100*pixel_types[key]/img_size, 2)
    return {k: v for k, v in sorted(pixel_types.items(), key=lambda item: item[1], reverse=True)}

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

RGBA_NAMES_MAP = {
    'Alpha Black': (0, 0, 0, 0),
    'Full Black': (0, 0, 0, 255),
    'Full White': (255, 255, 255, 255),
    'Original off black': (5, 7, 8, 255),

    'JavaScript Yellow': (241, 224, 90, 255), # #F1E05A
    'TypeScript Blue': (49, 120, 198, 255), # #3178C6
    'NodeJS Green': (51, 153, 51, 255), # #339933,
    'NPM Red': (193, 33, 39, 255), # #C12127
}

_ = RGBA_NAMES_MAP

# While filling in the original image, run this to get a report on the percentage
# of the image that is totally transparent, how much whitespace is left, and
# how close we are to hitting 60:30:10 for the four colours we're starting with.
(img, w, h) = load_image('./_default.png')
ratios = pixel_ratios(img, w, h, map_rgba_names=RGBA_NAMES_MAP)
for k, v in ratios.items():
    print(f'{k}: {v}')

# Recolour the original image's slightly off black to full black.
# recolour_image('./_default.png', './_default.png', {_['Original off black']: _['Full Black']})
