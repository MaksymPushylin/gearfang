"""The shared palette: every car and wheel uses these materials only.

P.paint is the colour a player can change, P.second the accent colour of the car.
"""
import gf

SPEC = {
    # repaintable
    "paint": dict(color="#ffffff", rough=0.28, paint=gf.MAIN),
    "paint_lo": dict(color="#b9b9c0", rough=0.45, paint=gf.MAIN),      # recessed or lower panels
    "second": dict(color="#ffffff", rough=0.32, paint=gf.SECOND),
    "second_lo": dict(color="#b9b9c0", rough=0.5, paint=gf.SECOND),
    # glass and voids
    "glass": dict(color="#121a24", rough=0.07, coat=1.0),
    "glass_lo": dict(color="#0c1118", rough=0.12, coat=1.0),
    "void": dict(color="#08090b", rough=0.95),                         # holes, wheel wells
    "gap": dict(color="#0c0d10", rough=0.9),                           # panel gaps
    "under": dict(color="#17191d", rough=0.9),
    # plastics and rubber
    "black": dict(color="#1a1c21", rough=0.55),
    "trim": dict(color="#2a2d34", rough=0.6),
    "grey": dict(color="#5b616b", rough=0.6),
    "rubber": dict(color="#17181b", rough=0.88),
    "rubber_hi": dict(color="#232529", rough=0.8),
    # metals
    "steel": dict(color="#a7afba", metal=0.85, rough=0.36),
    "bright": dict(color="#d5dce4", metal=0.9, rough=0.24),            # horns, blades, spikes
    "chrome": dict(color="#e4e9ee", metal=1.0, rough=0.12),
    "gun": dict(color="#4c535e", metal=0.8, rough=0.38),
    "iron": dict(color="#2e323a", metal=0.7, rough=0.5),
    "gold": dict(color="#f2b43a", metal=0.9, rough=0.26),
    "copper": dict(color="#c4703c", metal=0.9, rough=0.32),
    "rust": dict(color="#7d4a2e", metal=0.2, rough=0.9),
    # solid colours
    "white": dict(color="#f1f0ea", rough=0.4),
    "plate": dict(color="#f6f5ee", rough=0.45),
    "blue": dict(color="#1f5fb8", rough=0.45),
    "yellow": dict(color="#f2c230", rough=0.45),
    "red": dict(color="#cf2230", rough=0.4),
    "ivory": dict(color="#f3e6c6", rough=0.35, coat=0.5),
    "ivory_lo": dict(color="#c9a877", rough=0.5),
    "canvas": dict(color="#8b7a57", rough=0.95),
    "leather": dict(color="#6a4229", rough=0.8),
    "olive": dict(color="#56603a", rough=0.75),
    "wing": dict(color="#e9f1f6", rough=0.18, coat=1.0),               # insect wings
    # lights
    "head": dict(color="#ffe7b0", rough=0.3, emit=0.55),
    "head_w": dict(color="#cfeaff", rough=0.3, emit=0.55),
    "tail": dict(color="#ff2414", rough=0.35, emit=0.9),
    "amber": dict(color="#ff9518", rough=0.4, emit=0.55),
    "lens": dict(color="#dfe6ea", metal=0.35, rough=0.14, emit=0.05),    # reflectors, reversing lamps
    "teal": dict(color="#1fe9da", rough=0.4, emit=0.5),
    "fire": dict(color="#ff5a0c", rough=0.4, emit=0.55),
    "ember": dict(color="#ff9d1c", rough=0.4, emit=0.5),
    "ice": dict(color="#4fc8ff", rough=0.4, emit=0.5),
    "frost": dict(color="#6cc9ff", rough=0.18, emit=0.12),      # big ice crystals: they keep their shading
    "mint": dict(color="#3df0ae", rough=0.4, emit=0.5),
    "venom": dict(color="#9dff22", rough=0.4, emit=0.5),
    "blood": dict(color="#ff1426", rough=0.4, emit=0.6),
}


class Palette:
    def __getattr__(self, name):
        if name not in SPEC:
            raise AttributeError("no material '%s' in the palette" % name)
        return gf.mat(name, **SPEC[name])


P = Palette()
