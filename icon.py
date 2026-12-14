from PIL import Image
PAL = {
 '.': None,
 'K': (43, 29, 14),     # outline
 'E': (176, 136, 82),   # parchment shadow
 'P': (233, 211, 161),  # parchment
 'H': (247, 233, 197),  # parchment highlight
 'A': (63, 214, 210),   # world border
 'V': (40, 88, 160),    # deep water
 'W': (61, 127, 201),   # water
 'U': (120, 175, 230),  # wave glint
 'S': (232, 214, 150),  # sand
 'G': (98, 168, 63),    # grass
 'g': (62, 122, 42),    # grass shade
 'R': (214, 56, 43),    # red X
 'D': (255, 240, 170),  # path dots
 'F': (243, 198, 35),   # flag
 'f': (90, 60, 28),     # flag pole
}
# 22x22 map interior, drawn by hand
INNER = """
WWWWWWWWWWWWWWWWWWWWWW
WWUWWWWWWWWWWWWSSSSWWW
WWWWWWWWWWWWWWSGGGGSWW
WWWWWWWWWWWWWSGGfFFGSW
WWWWWWUWWWWWWSGGfFFgSW
WWWWWWWWWWWWWSGgfGggSW
WWWWWWWWWWWWWWSSSSSWWW
WWWWWWWWWWWDWWWWWWWWUW
WWWVVWWWWWWWWWWWWWWWWW
WWVVVVWWWWDWWWWWWWWWWW
WWWVVWWWWWWWWWWWWWVVWW
WWWWWWWWWDWWWWWWWVVVVW
WWWWWWWWWWWWWWWUWWVVWW
WWWSSSSSWDWWWWWWWWWWWW
WWSGGGGGSWWWWWWWWWWWWW
WSGRGGGRGSWWWWWWWUWWWW
WSGgRGRgGSWWWWWWWWWWWW
WSGGGRGGgSWWWWWWWWWWWW
WSGgRGRGgSWWWUWWWWWWWW
WSGRGgGRgSWWWWWWWWWWWW
WWSggGggSWWWWWWWWWWUWW
WWWSSSSSWWWWWWWWWWWWWW
"""
inner = INNER.strip().split("\n")
assert len(inner) == 22 and all(len(r) == 22 for r in inner), [len(r) for r in inner]

def dash(i):  # world-border dashes: two on, one off
    return 'A' if i % 3 != 2 else 'P'

grid = [['.'] * 32 for _ in range(32)]
# outline (rounded corners) and parchment
for x in range(2, 30):
    grid[1][x] = 'K'; grid[30][x] = 'K'
for y in range(2, 30):
    grid[y][1] = 'K'; grid[y][30] = 'K'
for y in range(2, 30):
    for x in range(2, 30):
        grid[y][x] = 'P'
for x in range(2, 30): grid[2][x] = 'H'          # top highlight
for y in range(2, 30): grid[y][2] = 'H'          # left highlight
for x in range(3, 30): grid[29][x] = 'E'         # bottom shadow
for y in range(3, 30): grid[y][29] = 'E'         # right shadow
# dashed world border ring at 4..27
for i, x in enumerate(range(4, 28)):
    grid[4][x] = dash(i); grid[27][x] = dash(i)
for i, y in enumerate(range(4, 28)):
    grid[y][4] = dash(i); grid[y][27] = dash(i)
for y in range(22):
    for x in range(22):
        grid[5 + y][5 + x] = inner[y][x]

im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
for y in range(32):
    for x in range(32):
        c = PAL[grid[y][x]]
        if c: im.putpixel((x, y), c + (255,))
im.save("icon32.png")
im.resize((128, 128), Image.NEAREST).save("pack.png")
im.resize((512, 512), Image.NEAREST).save("Drifter-icon-512.png")
print("ok")
