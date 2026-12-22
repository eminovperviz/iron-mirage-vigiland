"""End of the oil line: gate valve with hand wheel, flange and an elbow into the ground. Origin on the ground under the joint, the piece runs towards +z. Pipe axis y .55."""
from pipeline import *
from pipeline import flange as fl
flange = lambda m, z: fl(m, z, n=4)
VIEWS = [((2.6, 1.5, 3.2), (0, .6, .8), 46), ((-1.8, 1.3, -1.2), (0, .7, .7), 46)]
BODY = pm(0x7f9a94, 1.4)
def make(lod):
    m = Model('pipe_end', None, lod); s = 10
    m.cyl(.255, .04, FL, (0, AX, .028), axis='z', seg=s, b=0); m.lathe([(RP, .0), (RP, .32)], PIPE, (0, AX, 0), seg=s, axis='z'); flange(m, .34)
    m.lathe([(.17, .38), (.215, .54), (.215, .70), (.17, .86)], BODY, (0, AX, 0), seg=s, axis='z')          # valve body
    m.lathe([(.17, .55), (.15, .80), (.145, .86), (.23, .87), (.23, .955), (.13, .965), (.09, 1.10), (.06, 1.12)], BODY, (0, 0, .62), seg=s) # bonnet
    if not lod: [m.cyl(.014, .13, GALV, (.20 * math.cos(q), .915, .62 + .20 * math.sin(q)), seg=6, b=0) for q in np.arange(4) * TAU / 4 + .5]
    for x in (-.075, .075): bar(m, (x, 1.06, .62), (x * .8, 1.36, .62), .035, .02, BODY, (0, 0, 1))
    m.box(.17, .035, .05, BODY, (0, 1.37, .62), b=0); m.cyl(.017, .46, GALV, (0, 1.29, .62), seg=6); m.tor(.21, .017, YEL, (0, 1.43, .62), seg=12, seg2=4); m.cyl(.035, .05, YEL, (0, 1.43, .62), seg=8, b=0); [m.box(.41, .018, .03, YEL, (0, 1.43, .62), (0, q, 0), b=0) for q in ((0, math.pi / 2) if lod else (0, TAU / 6, TAU / 3))]
    flange(m, .90); R_ = .34; P = [(0, AX, .94), (0, AX, 1.08)] + [(0, AX - R_ + R_ * math.cos(q), 1.08 + R_ * math.sin(q)) for q in np.linspace(.2, math.pi / 2, 3 if lod else 5)] + [(0, -.6, 1.08 + R_)]
    m.tube(P, RP, FL, seg=10, straight=True, cap=False); m.lathe([(.40, -.3), (.40, .05), (.36, .08), (RP, .085)], CO, (0, 0, 1.42), seg=s)
    bx(m, .44, .92, .30, CO, (0, -.14, .62), b=.025); m.box(.10, .06, .22, mat(0x5a5f60, .5, .7), (0, .345, .62), b=0)
    colbox(m, .5, 1.45, 1.1, (0, .15, .55)); colbox(m, .5, 1.3, .55, (0, .05, 1.36)); return m.build(rays=30)
