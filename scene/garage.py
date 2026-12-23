"""A garage door left open at night, seen by a security camera. Own work. blender -b -P garage.py -- x out.png"""
import re, sys
from pathlib import Path
src = Path(__file__).with_name("basement.py").read_text()
exec(src[:src.index("# Room 5 x")])  # materials and helpers
plaster = mat("pl", (.5, .5, .48), .9, noise=.12, scale=3, bump=.2); drive = mat("dr", (.16, .16, .16), .9, noise=.4, scale=9, bump=.4); roof = mat("ro", (.1, .1, .1), .8, noise=.3); green = mat("gr", (.09, .12, .07), 1, noise=.7, scale=14, bump=1); glass = mat("gl", (.02, .02, .03), .05); panel = mat("pa", (.62, .62, .6), .5)
box((0, 0, -.05), (30, 30, .1), green, 0); box((0, -3.6, .0), (5.4, 9, .06), drive, 0)
for y in (-1.5, -3.3, -5.1): box((0, y, .032), (5.4, .02, .005), black, 0)
W2 = 1.6  # half the opening
box((-3.3, 1.0, 1.5), (3.4, .3, 3.0), plaster, 0); box((3.3, 1.0, 1.5), (3.4, .3, 3.0), plaster, 0); box((0, 1.0, 2.7), (3.2, .3, .6), plaster, 0)
box((0, .75, 3.05), (10.4, 1.1, .12), roof, 0); box((0, .24, 2.98), (10.4, .1, .14), white, .01)
for x in (-1.66, 1.66): box((x, .84, 1.2), (.12, .06, 2.4), white, .005)
box((0, .84, 2.44), (3.44, .06, .12), white, .005)
box((0, 6.2, 1.4), (5, .1, 2.8), wall, 0); box((-2.4, 3.6, 1.4), (.1, 5.2, 2.8), wall, 0); box((2.4, 3.6, 1.4), (.1, 5.2, 2.8), wall, 0); box((0, 3.6, 2.6), (5, 5.2, .1), wall, 0); box((0, 3.6, .01), (4.8, 5.2, .06), floor, 0)
for i in range(2): box((0, 1.05, 2.14 + i * .22), (3.2, .05, .20), panel, .012)  # the door, rolled up
# inside: workbench, shelf, boxes, bicycle, car
box((1.55, 5.85, .9), (1.5, .6, .06), wood); [box((x, 5.85, .45), (.07, .5, .9), wood) for x in (.9, 2.2)]
for z in (1.35, 1.8): box((1.55, 6.0, z), (1.5, .3, .03), wood, .003)
for z in (1.365, 1.815, .93):
    x = .9
    while x < 2.1: w = random.uniform(.15, .3); h = random.uniform(.14, .3); box((x + w / 2, 5.98, z + h / 2), (w, .22, h), random.choice((card, white, black, steel)), .006); x += w + .06
# car, seen from behind
paint = mat("car", (.33, .34, .36), .22, .5); X = -.62
box((X, 3.75, .62), (1.74, 3.9, .56), paint, .12); c = box((X, 4.0, 1.12), (1.5, 2.2, .56), paint, .2); box((X, 2.93, 1.15), (1.24, .1, .36), glass, .05)
box((X, 1.80, .42), (1.7, .12, .2), black, .04)
for s in (-1, 1):
    box((X + s * .66, 1.80, .72), (.3, .06, .15), mat("lamp", (.5, .08, .06), .15), .03); cyl((X + s * .72, 2.55, .32), (X + s * .92, 2.55, .32), .32, black); box((X + s * .95, 3.2, 1.0), (.2, .1, .13), paint, .04)
box((X, 1.79, .66), (.5, .03, .12), white, .01)
# outside: a wheelie bin, hedge, wall lamp, door
box((2.55, .45, .5), (.52, .55, 1.0), mat("bin", (.08, .09, .08), .5), .04); box((2.55, .43, 1.03), (.56, .62, .07), black, .03)
box((4.0, .84, 1.05), (.95, .05, 2.1), mat("dd", (.2, .22, .24), .5), .01); box((4.0, .81, 1.55), (.5, .03, .7), glass, .005)
for i in range(60): 
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.25, .42), subdivisions=3, location=(-3.3 + random.uniform(-.3, .3), .2 - i * .11, random.uniform(.2, .75))); bpy.context.object.data.materials.append(green)
src2 = src[src.index("cd = bpy.data.cameras"):]
src2 = src2.replace("cd.lens = 23; cam.location = (.7, .6, 2.12)", "cd.lens = 25; cam.location = (3.3, -5.2, 2.85)").replace("(2.5, 3.5, .62)", "(.15, 1.6, 1.0)").replace("(.6, .42, 2.27), 330", "(3.3, -5.3, 3.0), 700").replace('light("AREA", (2.5, 2.2, 2.38), 9, 1.6)', 'light("AREA", (0, 3.4, 2.5), 150, 1.2)')
exec(src2)
