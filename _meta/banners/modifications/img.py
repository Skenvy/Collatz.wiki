#!/usr/bin/env python

# Under the CC-BY-SA-4.0, https://creativecommons.org/licenses/by-sa/4.0/

import os
from PIL import Image

from rgba_names import RGBA_NAMES_MAP as COLOURS

ORIGINAL_PATH = '../ORIGINAL.png'
BLANK_PATH = './_blank.png'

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
                 disregard_colours=[COLOURS['Alpha Black'], COLOURS['Alpha White'], COLOURS['Full Black']]):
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

def totalise_percentage_meta_ratios(meta_ratios):
    # meta_ratios = [('outer ratio of this set', {'colour name xyz': 'inner ratio', ...}), ...]
    total_ratios = {}
    for (outer_ratio, inner_ratios) in meta_ratios:
        for colour, inner_ratio in inner_ratios.items():
            total_ratios[colour] = outer_ratio*inner_ratio + total_ratios.get(colour, 0)
    sum_ratios = sum(total_ratios.values())
    for colour, ratio in total_ratios.items():
        total_ratios[colour] = round(100*ratio/sum_ratios)
    return total_ratios

def how_to_reach_ratios(image_path, desired_ratios):
    (img, w, h) = load_image(image_path)
    actual_ratios = pixel_ratios(img, w, h, map_rgba_names=COLOURS)
    total_percentages = totalise_percentage_meta_ratios(desired_ratios)
    for colour in [colour for colour in actual_ratios.keys() if colour not in total_percentages.keys()]:
        print(f'Found colour {colour} present that is not desired at all. Remove all {actual_ratios[colour]}% of it!')
    for colour, target_percent in total_percentages.items():
        if target_percent == actual_ratios.get(colour, 0):
            print(f'Colour {colour} is at its desired percentage {target_percent}% already. Do nothing with it.')
        elif target_percent > actual_ratios.get(colour, 0):
            print(f'Colour {colour} is LESS than its desired percentage {target_percent}% already. Add more of it.')
        else:
            print(f'Colour {colour} is MORE than its desired percentage {target_percent}% already. Remove some of it.')

def recolour_image(path, new_path, recolour_map):
    with Image.open(path) as src:
        (width, height) = src.size
        pixels = src.load()
        for x in range(width):
            for y in range(height):
                if pixels[x,y] in recolour_map.keys():
                    src.putpixel((x, y), recolour_map[pixels[x,y]])
        src.save(new_path)

def recreate_blank_image():
    touch_spots = [(228, 134)]
    if os.path.exists(BLANK_PATH):
        os.remove(BLANK_PATH)
    with Image.open(ORIGINAL_PATH) as img:
        img = img.rotate(270, Image.NEAREST, expand=1)
        (width, height) = img.size
        pixels = img.load()
        for x in range(width):
            for y in range(height):
                if pixels[x,y] == COLOURS['Original off black']:
                    img.putpixel((x, y), COLOURS['Full Black'])
        for (x,y) in touch_spots:
            img.putpixel((x, y), COLOURS['Full Black'])
        img.save(BLANK_PATH)


recreate_blank_image()

# While filling in the original image, run this to get a report on the percentage
# of the image that is totally transparent, how much whitespace is left, and
# how close we are to hitting 60:30:10 for the colours we're starting with.
image_path = BLANK_PATH
report_pixel_ratios(image_path)

# Recolour the original image's slightly off black to full black.
# image_path = BLANK_PATH
# recolour_image(image_path, image_path, {COLOURS['Original off black']: COLOURS['Full Black']})
