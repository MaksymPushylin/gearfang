"""Navigation and interface: ui_<name>."""
from parts import *


def chevron(x, y, w, h, t, a=0):
    """Chevron with the tip in (x, y) that points right, turned by a."""
    return line([(-w, -h / 2), (0, 0), (-w, h / 2)], t, join="miter").rot(a).move(x, y)


@icon("ui_garage")
def garage():
    s = poly([(7, 88, 2), (7, 34, 4), (48, 7, 4), (89, 34, 4), (89, 88, 2)]) - rect(18, 37, 78, 90)
    return s + rect(24, 43, 72, 49, 1.5) + car_rear(48, 71, 0.74)


@icon("ui_parts")
def parts_():
    s = rect(20, 8, 76, 48, 4) - rect(10, 16.5, 86, 22.5) - rect(10, 29, 86, 35)
    s = s + rect(26, 10, 70, 40)
    r = poly([(41, 44), (55, 44), (57, 66), (39, 66)]) + circle(48, 76, 15) - circle(48, 76, 6.5)
    return s + r


@icon("ui_container")
def container():
    """Shipping container from the corner: doors on the left, ribbed side on the right."""
    top = poly([(5, 26, 2), (58, 7, 2), (91, 17, 2), (35, 37, 2)])
    door = poly([(5, 33, 2), (32, 43, 1), (32, 90, 2), (5, 78, 2)])
    door = door - poly([(15.5, 30), (21.5, 32), (21.5, 90), (15.5, 88)])
    side = poly([(38, 43, 1), (91, 24, 2), (91, 71, 2), (38, 90, 2)])
    k = -19.0 / 53
    for x in (43.8, 55.6, 67.4, 79.2):
        side = side - poly([(x, 50 + k * (x - 38)), (x + 6, 50 + k * (x + 6 - 38)), (x + 6, 82 + k * (x + 6 - 38)), (x, 82 + k * (x - 38))], 1)
    return top + door + side


@icon("ui_alliance")
def alliance():
    """Shield with a nut in front of two crossed wrenches."""
    w = wrench(48, 48, 118, 12, 45, 15, 11)
    s = shield(28, 24, 68, 84, 3)
    return (both(w) - grow(s, 5.5)) + s - (ngon(48, 48, 12.5, 6, 30, 1) - circle(48, 48, 4.5))


@icon("ui_quests")
def quests():
    s = rect(11, 13, 85, 91, 6) - rect(28, 4, 68, 27.5, 5) + rect(34.5, 5, 61.5, 21, 4)
    for y in (45, 71):
        s = s - rect(51, y - 4, 76, y + 4, 1.5) - line([(20, y - 1), (28.5, y + 7.5), (43, y - 8)], 8)
    return s


def cup(cx=48, cy=48, k=1.0):
    s = poly([(-23, -40, 3), (23, -40, 3), (22, -14, 16), (6, 7, 5), (6, 20), (-6, 20), (-6, 7, 5), (-22, -14, 16)])
    s = s + both(arc(21, -25, 13, -90, 92, 8), 0)
    s = s + poly([(-14, 17, 2), (14, 17, 2), (18, 27, 1), (-18, 27, 1)]) + rect(-25, 33, 25, 42, 3)
    return s.scale(k).move(cx, cy)


@icon("ui_rating")
def rating():
    return cup() - star(48, 26, 12, 0.46, rad=0.5)


@icon("ui_shop")
def shop():
    s = line([(4, 15), (19, 15), (32, 65), (80, 65)], 9, r=3)
    return s + poly([(26, 25, 2), (91, 25, 4), (81, 54, 3), (33.5, 54, 2)]) + circle(40, 81, 8) + circle(72, 81, 8)


@icon("ui_settings")
def settings():
    return gear(48, 48, 43, 8, hole=15)


@icon("ui_mail")
def mail():
    return rect(5, 17, 91, 79, 6) - line([(0, 20), (48, 55), (96, 20)], 7)


@icon("ui_chat")
def chat():
    s = rect(5, 10, 91, 70, 14) + poly([(20, 60), (20, 91, 3), (50, 66)])
    return s - circle(27, 40, 6.5) - circle(48, 40, 6.5) - circle(69, 40, 6.5)


@icon("ui_back")
def back():
    return line([(47, 14), (14, 48), (47, 82)], 15) + rect(21, 40.5, 91, 55.5, (0, 2, 2, 0))


@icon("ui_close")
def close():
    b = rect(4, 40, 92, 56, 3)
    return b.rot(45, 48, 48) + b.rot(-45, 48, 48)


@icon("ui_plus")
def plus():
    return rect(9, 39.5, 87, 56.5, 3) + rect(39.5, 9, 56.5, 87, 3)


@icon("ui_minus")
def minus():
    return rect(9, 39.5, 87, 56.5, 3)


@icon("ui_check")
def check():
    return line([(10, 50), (37, 76), (87, 22)], 16)


def shackle(cx, y, r=19, w=10, l=16, rr=None):
    return arc(cx, y, r, 180, 360, w) + rect(cx - r - w / 2, y - 0.01, cx - r + w / 2, y + l) + rect(cx + r - w / 2, y - 0.01, cx + r + w / 2, y + (l if rr is None else rr))


@icon("ui_lock")
def lock():
    s = rect(14, 42, 82, 90, 6) - circle(48, 61, 7.5) - rect(44.5, 61, 51.5, 78, 2)
    return s + shackle(48, 30)


@icon("ui_unlock")
def unlock():
    s = rect(5, 42, 69, 90, 6) - circle(37, 61, 7.5) - rect(33.5, 61, 40.5, 78, 2)
    return s + shackle(71, 29, 17, 10, 16, 8)


@icon("ui_star")
def star_():
    return star(48, 51, 45, 0.48, rad=4)


@icon("ui_star_empty")
def star_empty():
    return star(48, 51, 45, 0.48, rad=4) - star(48, 51, 27.5, 0.48, rad=1.5)


@icon("ui_info")
def info():
    return circle(47, 17, 10) + poly([(30, 34, 2), (57, 34, 2), (57, 78), (68, 78, 2), (68, 89, 2), (28, 89, 2), (28, 78, 2), (39, 78), (39, 45), (30, 45, 2)])


@icon("ui_play")
def play():
    return poly([(22, 7, 6), (88, 48, 6), (22, 89, 6)])


@icon("ui_flag")
def flag():
    s = rect(7, 5, 16, 92, 3)
    w, h = 19, 18
    for i in range(4):
        for j in range(3):
            if (i + j) % 2 == 0:
                s = s + rect(16 + w * i, 8 + h * j, 16 + w * (i + 1), 8 + h * (j + 1))
    return s


@icon("ui_user")
def user():
    return circle(48, 27, 20) + rect(11, 53, 85, 90, (28, 28, 4, 4))


@icon("ui_users")
def users():
    m = circle(48, 32, 16) + rect(21, 54, 75, 88, (22, 22, 4, 4))
    side = circle(20, 28, 11.5) + rect(2, 45, 40, 74, (16, 16, 3, 3))
    return both(side) - grow(circle(48, 32, 16) + rect(21, 54, 75, 92, (22, 22, 0, 0)), 6) + m


@icon("ui_crown")
def crown():
    s = poly([(9, 28, 2), (30, 46, 1), (48, 16, 2), (66, 46, 1), (87, 28, 2), (79, 73, 3), (17, 73, 3)])
    return s + circle(9, 26, 6.5) + circle(87, 26, 6.5) + circle(48, 14, 7) + rect(17, 79, 79, 89, 3)


@icon("ui_trash")
def trash():
    s = poly([(17, 32, 1), (79, 32, 1), (73, 91, 5), (23, 91, 5)]) + rect(8, 17, 88, 26, 3) + (rect(33, 4, 63, 20, 4) - rect(40, 11, 56, 20))
    for x, k in ((34, 0.05), (48, 0), (62, -0.05)):
        s = s - rect(x - 3.2, 42, x + 3.2, 80, 2)
    return s


@icon("ui_dismantle")
def dismantle():
    """A nut cracked in two, splinters fly."""
    n = nut(48, 54, 37, 13, 0)
    z = [(52, 0), (44, 34), (54, 50), (42, 64), (50, 110)]
    left = poly([(-40, 0)] + z + [(-40, 110)])
    a = (n & left).rot(-7, 48, 91).move(-5, 0)
    b = (n - left).rot(7, 48, 91).move(5, 0)
    return a + b + poly([(44, 14, 1), (52, 14, 1), (48, 26, 1)]) + poly([(24, 6, 1), (32, 4, 1), (32, 15, 1)]) + poly([(72, 6, 1), (64, 4, 1), (64, 15, 1)])


@icon("ui_upgrade")
def upgrade():
    return line([(14, 48), (48, 16), (82, 48)], 15) + line([(14, 82), (48, 50), (82, 82)], 15)


@icon("ui_refresh")
def refresh():
    a = arc(48, 48, 32, 188, 318, 11) + head(82, 47, 78, 26, 34)
    return a + a.rot(180, 48, 48)


SPK = poly([(4, 34, 3), (22, 34, 1), (45, 11, 3), (45, 85, 3), (22, 62, 1), (4, 62, 3)])


@icon("ui_sound")
def sound():
    return SPK + arc(42, 48, 21, -48, 48, 9) + arc(42, 48, 40, -48, 48, 9)


@icon("ui_sound_off")
def sound_off():
    x = rect(53, 43, 91, 53, 2)
    return SPK + x.rot(45, 72, 48) + x.rot(-45, 72, 48)


def notes():
    s = rect(31, 18, 40, 76) + rect(78, 10, 87, 68) + poly([(31, 17, 2), (87, 6, 2), (87, 25), (31, 36)])
    return s + ellipse(0, 0, 15, 11).rot(-18).move(26, 76) + ellipse(0, 0, 15, 11).rot(-18).move(73, 68)


@icon("ui_music")
def music():
    return notes()


@icon("ui_music_off")
def music_off():
    return slash(notes(), 9, 11, 85, 87)


@icon("ui_vibration")
def vibration():
    p = rect(29, 8, 67, 88, 7) - rect(37, 18, 59, 70, 1.5)
    z = line([(19, 26), (11, 37), (19, 48), (11, 59), (19, 70)], 7, join="round", cap="round")
    return p + both(z)


BIG = poly([(6, 32, 4), (44, 32), (44, 8, 4), (91, 48, 5), (44, 88, 4), (44, 64), (6, 64, 4)])


@icon("ui_arrow_right")
def arrow_right():
    return BIG


@icon("ui_arrow_left")
def arrow_left():
    return BIG.flipx(48)


@icon("ui_drift")
def drift():
    s = car_rear(50, 30, 0.92).rot(-9, 50, 30)
    t = brush([(30, 58), (42, 67), (28, 78), (38, 92)], [9, 9], 10)
    return s + t + t.move(30)


@icon("ui_brake")
def brake():
    """Brake disc with the caliper."""
    d = circle(41, 48, 37) - circle(41, 48, 20.5) + circle(41, 48, 14) - circle(41, 48, 5)
    for a in range(75, 300, 42):
        d = d - circle(41 + 29.5 * cos(radians(a)), 48 + 29.5 * sin(radians(a)), 3.7)
    c = arc(41, 48, 42, -40, 40, 21)
    c = c + (rect(74, 26, 91, 70, 5) & rect(70, 20, 96, 76))
    return d - grow(c, 5.5) + c


@icon("ui_nitro")
def nitro():
    f = flame(48, 92, 66, 88)
    return f - flame(49, 93, 28, 38)


@icon("ui_clock")
def clock():
    return circle(48, 48, 42) - line([(48, 20), (48, 50), (66, 61)], 9)


@icon("ui_gift")
def gift():
    s = rect(7, 33.5, 89, 51, 3) + rect(13, 57, 83, 92, 3) - rect(44.5, 26, 51.5, 95)
    b = ellipse(0, 0, 15, 9) - ellipse(0, 0, 7, 3)
    return s + both(b.rot(28).move(33, 17))


@icon("ui_medal")
def medal():
    r = poly([(18, 5, 2), (39, 5, 2), (56, 33), (36, 38)])
    s = both(r) - circle(48, 62, 35)
    return s + circle(48, 62, 29) - star(48, 62, 17, 0.46, rad=0.5)


@icon("ui_edit")
def edit():
    s = rect(-11, -46, 11, -34, 3) + rect(-11, -28, 11, 24) + poly([(-11, 30), (11, 30), (0, 50, 2)])
    return s.rot(45).move(47, 47)


@icon("ui_search")
def search():
    return ring(39, 39, 27, 12) + line([(61, 61), (82, 82)], 16, cap="round")


@icon("ui_send")
def send():
    """Paper plane."""
    return poly([(4, 46, 3), (85, 8, 1), (33, 57, 1)]) + poly([(92, 9, 2), (69, 88, 3), (40, 63, 1)]) + poly([(32, 65, 1), (46, 77, 1), (35, 88, 2)])


@icon("ui_eye")
def eye():
    return path("M3 48C16 26 32 16 48 16C64 16 80 26 93 48C80 70 64 80 48 80C32 80 16 70 3 48Z") - circle(48, 48, 21) + circle(48, 48, 12)


@icon("ui_eye_off")
def eye_off():
    return slash(eye(), 14, 14, 82, 82)


@icon("ui_report")
def report():
    s = poly([(48, 4, 8), (94, 87, 8), (2, 87, 8)])
    return s - poly([(42, 32, 2), (54, 32, 2), (52, 60, 2), (44, 60, 2)]) - circle(48, 72, 6)


@icon("ui_link")
def link():
    """Two open links and the bar that they share."""
    a = rect(-46, -20.5, 46, 20.5, 20.5) - rect(-36, -10.5, 36, 10.5, 10.5)
    s = a - rect(-6, -30, 6, 30) + rect(-21, -4.5, 21, 4.5, 4.5)
    return s.rot(-45).move(48, 48)


@icon("ui_key")
def key():
    s = ring(-24, 0, 16, 12) + rect(-10, -6, 46, 6, 2) + rect(21, 2, 30, 19, 2) + rect(36, 2, 46, 22, 2)
    return s.rot(45).move(44, 44).move(2, -2)


@icon("ui_bolt")
def bolt_():
    return bolt(48, 48, 1.04)


@icon("ui_speed")
def speed():
    s = arc(48, 57, 37, 150, 390, 13)
    for a in (195, 233):
        s = s - rect(24, -3.2, 60, 3.2).rot(a).move(48, 57)
    n = poly([(-7, 0), (0, -40, 1.5), (7, 0)]).rot(40).move(48, 57)
    return s - grow(n, 5) + n + circle(48, 57, 10)


@icon("ui_accel")
def accel():
    """Three chevrons, each one taller."""
    return chevron(22.5, 63, 14, 28, 11) + chevron(52, 56, 21, 44, 12.5) + chevron(84, 48, 31, 66, 14)


@icon("ui_handling")
def handling():
    s = ring(48, 48, 36, 12) + circle(48, 48, 12)
    return s + rect(10, 41, 44, 53) + rect(52, 41, 86, 53) + rect(42, 52, 54, 84)


@icon("ui_armor")
def armor():
    return shield() - (shield(22, 19, 74, 78, 1) & rect(48, 0, 96, 96))


@icon("ui_power")
def power():
    s = ring(48, 48, 28, 10)
    return s + turns(rect(43, 4, 53, 32, 2), 4) + circle(48, 48, 7)


def up_arrow(cx, y0, y1, w=11, h=30, l=24):
    return rect(cx - w / 2, y0 + l - 3, cx + w / 2, y1, 2) + head(cx, y0, -90, l, h)


@icon("ui_sort")
def sort():
    a = up_arrow(28, 8, 88, 12, 38, 28)
    return a + a.rot(180, 48, 48)


@icon("ui_filter")
def filter_():
    return poly([(6, 10, 4), (90, 10, 4), (59, 50, 3), (59, 78, 3), (37, 91, 3), (37, 50, 3)])


@icon("ui_exit")
def exit_():
    s = rect(8, 7, 60, 89, 4) - rect(18, 17, 62, 79)
    s = s + rect(50, 7, 60, 26, (0, 4, 0, 0)) + rect(50, 70, 60, 89, (0, 0, 4, 0))
    return s + rect(30, 42, 74, 54, 2) + head(93, 48, 0, 26, 38)


@icon("ui_bot")
def bot():
    s = rect(15, 28, 81, 86, 11) - circle(34, 52, 8) - circle(62, 52, 8) - rect(32, 68, 64, 75, 2)
    return s + rect(44, 14, 52, 30) + circle(48, 11, 7) + rect(2.5, 44, 9, 68, 2) + rect(87, 44, 93.5, 68, 2)


def waves():
    s = circle(48, 80, 9)
    for r in (26, 43, 60):
        s = s + arc(48, 80, r, 226, 314, 9.5)
    return s


@icon("ui_wifi")
def wifi():
    return waves()


@icon("ui_wifi_off")
def wifi_off():
    return slash(waves(), 14, 10, 84, 80)


@icon("ui_donate")
def donate():
    h = poly([(24, 60, 3), (44, 58, 6), (56, 65, 4), (66, 65, 3), (84, 53, 5), (93, 60, 5), (68, 82, 8), (24, 86, 3)])
    h = h - line([(46, 74.5), (68, 74.5)], 6, cap="round")
    return h + rect(5, 56, 17, 90, 3) + nut(54, 28, 22, 9, 30)


@icon("ui_paint")
def paint():
    s = rect(42, 46, 84, 92, 5) + poly([(49, 28, 3), (77, 28, 3), (84, 40, 1), (42, 40, 1)]) - rect(36, 57, 90, 63) + rect(54, 8, 72, 22, 3)
    for x, y, r in ((42, 15, 4.5), (28, 8, 5), (28, 23, 5), (12, 6.5, 5.5), (12, 23, 5.5), (12, 39.5, 5.5)):
        s = s + circle(x, y, r)
    return s


@icon("ui_camera")
def camera():
    s = rect(5, 24, 91, 83, 7) + poly([(30, 26), (36, 13, 3), (60, 13, 3), (66, 26)])
    return s - circle(48, 53, 21) + circle(48, 53, 13) - circle(79, 36, 4)


@icon("ui_phone")
def phone():
    return rect(22, 5, 74, 91, 8) - rect(30, 16, 66, 71, 1.5) - rect(41, 77, 55, 84, 3)


@icon("ui_copy")
def copy():
    f = rect(34, 30, 86, 91, 5)
    return rect(10, 5, 62, 66, 5) - grow(f, 6.5) + f


@icon("ui_skull")
def skull():
    s = path("M48 6C72 6 88 22 88 44C88 56 82 64 74 68L72 84C72 88 70 90 66 90H30C26 90 24 88 24 84L22 68C14 64 8 56 8 44C8 22 24 6 48 6Z")
    s = s - both(poly([(57, 38, 5), (77, 36, 5), (75, 54, 6), (61, 56, 4)])) - poly([(48, 55, 1), (54, 67, 1), (42, 67, 1)])
    return s - rect(36.8, 77, 42.8, 92) - rect(53.2, 77, 59.2, 92)


@icon("ui_home")
def home():
    s = poly([(48, 6, 4), (92, 46, 3), (84, 54, 3), (48, 21), (12, 54, 3), (4, 46, 3)])
    b = poly([(48, 30), (78, 57), (78, 90, 3), (18, 90, 3), (18, 57)]) - rect(39, 62, 57, 92, (2, 2, 0, 0))
    return s + b


@icon("ui_map")
def map_():
    a = poly([(6, 18, 3), (31, 8), (31, 78), (6, 88, 3)])
    b = poly([(37, 8), (59, 18), (59, 88), (37, 78)])
    c = poly([(65, 18), (90, 8, 3), (90, 78, 3), (65, 88)])
    return a + b + c


@icon("ui_trophy_up")
def trophy_up():
    return cup(32, 48, 0.78) + up_arrow(79, 12, 84, 12, 30, 26)


@icon("ui_trophy_down")
def trophy_down():
    return cup(32, 48, 0.78) + up_arrow(79, 12, 84, 12, 30, 26).flipy(48)


def wheels(y, *xr, gap=5):
    """(x, r) pairs: what the body gives away and the wheels."""
    cut = add = None
    for x, r in xr:
        c, a = circle(x, y, r + gap), circle(x, y, r) - circle(x, y, r * 0.34)
        cut = c if cut is None else cut + c
        add = a if add is None else add + a
    return cut, add


@icon("ui_sprint")
def sprint():
    """Low wedge with a wing."""
    b = poly([(4, 66, 2), (4, 52, 4), (16, 47, 4), (34, 45, 6), (46, 34, 8), (62, 34, 10), (76, 45, 8), (94, 53, 5), (94, 66, 3)])
    b = b - poly([(43, 45, 1), (50, 39.5, 1.5), (60, 39.5, 3), (66, 45, 1)])
    c, w = wheels(68, (22, 11), (75, 11))
    return b - c + w + poly([(2, 30, 1.5), (22, 33, 1.5), (22, 40, 1.5), (2, 37, 1.5)]) + rect(11, 35, 17, 50)


@icon("ui_tank")
def tank():
    """Tall truck with a ram plate."""
    b = poly([(6, 66, 2), (6, 40, 2), (34, 40, 1), (34, 20, 5), (58, 20, 5), (68, 40, 3), (80, 43, 4), (80, 66, 2)])
    b = b - poly([(42, 28, 1.5), (54, 28, 1.5), (60, 40, 1.5), (42, 40, 1.5)])
    c, w = wheels(68, (24, 15), (64, 15))
    return b - c + w + poly([(85, 34, 2), (93, 42, 3), (93, 74, 3), (85, 80, 2)])


@icon("ui_drift_class")
def drift_class():
    """Coupe with a high wing, smoke from the rear wheel."""
    b = poly([(20, 60, 2), (20, 42, 4), (36, 38, 5), (48, 23, 7), (66, 23, 8), (78, 37.5, 6), (94, 43, 5), (94, 60, 3)])
    b = b - poly([(44, 38, 1), (51, 30, 1.5), (63, 30, 2.5), (70, 38, 1)])
    c, w = wheels(61, (41, 12), (79, 12))
    s = circle(16, 73, 12.5) + circle(31, 83, 8)
    return b - c - grow(s, 6) + w + s + poly([(6, 14, 1.5), (36, 14, 1.5), (36, 23, 1.5), (6, 23, 1.5)]) + rect(21, 20, 29, 46)


@icon("ui_gun_class")
def gun_class():
    """Car with a gun turret."""
    b = poly([(6, 68, 2), (6, 50, 4), (24, 46, 5), (32, 38, 4), (60, 38, 5), (75, 45, 5), (93, 51.5, 5), (93, 68, 3)])
    c, w = wheels(68, (24, 11), (75, 11))
    g = poly([(30, 33, 1), (34, 20, 3), (52, 20, 3), (56, 33, 1)]) + rect(48, 21, 90, 28, 1) + rect(82, 18, 92, 31, 2)
    return b - c + w + g
