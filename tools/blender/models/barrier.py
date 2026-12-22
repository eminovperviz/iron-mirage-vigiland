"""Concrete safety barrier, 3 m along z, .64 wide at the foot, .86 high. Origin on the ground in the middle."""
from build_parts import *
VIEWS = [((2.6, 1.3, 2.9), (0, .4, 0), 44), ((1.3, .8, -2.2), (0, .45, -1.1), 44)]
CO = tex('concrete', 0xd2c7b4, 1.25); RD = tex('concrete', 0xd8492f, 1.25); WH = tex('concrete', 0xffffff, .9); BAR = mat(0x7a4128, .85, .4)
def make(lod):
    m = Model('barrier', None, lod); R = random.Random(2); P = [(.32, 0), (.32, .10), (.30, .14), (.215, .265), (.13, .42), (.112, .62), (.095, .82), (.075, .86)]; P = [P[i] for i in (0, 2, 4, 7)] if lod else P
    prof = P + [(-x, y) for x, y in P[::-1]]; Z = [-1.5, -1.47, -1.1, -.55, 0, .55, 1.1, 1.47, 1.5] if not lod else [-1.5, 0, 1.5]
    chip = [(-1.42, .80, .16, .055), (1.46, .12, .2, .06), (.35, .86, .11, .035), (1.4, .84, .12, .04), (-1.45, .1, .14, .05), (-.5, .86, .07, .025)]
    def pt(x, y, z, s=1.):
        q = 1.0 if lod else 1 - .06 * (abs(z) > 1.49); v = Vector((x * q, y - (.012 if abs(z) > 1.49 and y > .8 else 0), z))
        for cz, cy, w, d in chip if not lod else (): f = math.exp(-((z - cz) / w) ** 2 - ((y - cy) / w) ** 2); v.x -= math.copysign(d * f, x) * .8; v.y -= d * f * (y > .5); v.z -= math.copysign(d * f, z) * (abs(z) > 1.4)
        return v
    if not lod: Z = sorted({*Z, -1.42, -1.3, -.75, -.62, -.5, -.42, .22, .30, .36, .42, .5, 1.22, 1.32, 1.4, -.25, .8, -.9})
    bm = bmesh.new(); V = [[bm.verts.new(pt(x, y, z)) for x, y in prof] for z in Z]
    for A, B in zip(V, V[1:]):
        for j in range(len(prof) - 1): bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    bm.faces.new(V[0][::-1]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
    if sum(f.normal.y for f in bm.faces if f.calc_center_median().y > .8) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, CO)
    # painted blocks: thin skins following the profile
    for i in range(6):
        z0 = -1.32 + i * .44; w = .44; mt = RD if i % 2 == 0 else WH; top = [(x + math.copysign(.003, x), y + (.003 if y > .85 else 0)) for x, y in ([(.128, .44), (.113, .62), (.0955, .815), (.0765, .8585)] if not lod else [(.128, .44), (.0765, .8585)])]; pp = top + [(-x, y) for x, y in top[::-1]]
        bm = bmesh.new(); zz = [z for z in Z if z0 + .03 < z < z0 + w - .03]; zz = [z0] + zz + [z0 + w]; V = [[bm.verts.new(pt(x, y, z)) for x, y in pp] for z in zz]
        for A, B in zip(V, V[1:]):
            for j in range(len(pp) - 1): bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
        m.add(bm, mt)
    # drain slots, lifting eyes, joint hooks, rebar in the broken corner
    for z in (-.75, .75): [m.box(.012, .09, .42, GAP, (s * .3165, .045, z), b=0) for s in (-1, 1)]
    for z in (-.8, .8): m.tube([(0, .84, z - .07), (0, .93, z - .06), (0, .93, z + .06), (0, .84, z + .07)], .011, BAR, seg=5, per=2 if lod else 3)
    for s in (-1, 1): [m.tube([(-.04, y, s * 1.48), (-.05, y, s * 1.56), (.05, y, s * 1.56), (.04, y, s * 1.48)], .012, BAR, seg=5, per=2) for y in (.3, .62)]
    if not lod: m.tube([(.03, .72, -1.40), (.035, .80, -1.49), (.06, .83, -1.57)], .008, BAR, seg=5); m.tube([(.22, .10, 1.42), (.24, .11, 1.55)], .008, BAR, seg=5)
    hull(m, [(x, y, z) for z in (-1.5, 1.5) for x, y in ((.32, 0), (-.32, 0), (.3, .14), (-.3, .14), (.13, .42), (-.13, .42))]); hull(m, [(x, y, z) for z in (-1.5, 1.5) for x, y in ((.13, .42), (-.13, .42), (.09, .86), (-.09, .86))]); return m.build(rays=32)
