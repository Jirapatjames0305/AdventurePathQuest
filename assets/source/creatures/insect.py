"""What the spiders and the beetles share: glow that follows the painted colour, and a gait for any number of legs."""
import kit
from kit import *
_animate = kit.animate
def animate(arm, body, rig, clips):
    """A glowing material shines in its painted colours, so a pupil stays dark."""
    for m in body.data.materials:
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        if b.inputs["Emission Strength"].default_value > 0 and sum(b.inputs["Emission Color"].default_value[:3]) < 2.99: m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
    _animate(arm, body, rig, clips)
kit.animate = animate
def feet(d):
    """{pair: (out, back, up)} -> the same offsets for the left and the right leg."""
    return {"%d%s" % (n, s): (i * x, y, z) for n, (x, y, z) in d.items() for i, s in ((1, "L"), (-1, "R"))}
def gait(pairs, frames, stride, lift, body, lag=.05):
    """Neighbouring legs take turns: half of them carry while the others swing. body(a, a2) gives the rest of the pose."""
    print("STRIDE %.2f m/s" % (stride / (.5 * frames / FPS)))
    def walk(t):
        p = body(t * math.tau)
        for n in range(1, pairs + 1):
            for s in "LR":
                u = (t + .5 * ((n + (s == "R")) % 2) + lag * (n - 1)) % 1
                if u < .5: p["%d%s" % (n, s)] = (0, stride * (u / .5 - .5), 0)
                else: w = (u - .5) / .5; p["%d%s" % (n, s)] = (0, stride * (.5 - w * w * (3 - 2 * w)), lift * math.sin(math.pi * w))
        return p
    return frames, walk
