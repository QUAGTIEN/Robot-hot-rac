"""Bo tri toa do toan bo robot nhat rac (uoc luong tu anh that).

He truc the gioi (mm): x = huong tien (phia choi quet), y = ben trai, z = len tren, mat dat z = 0.
Moi instance: (ten_part, R 3x3, t 3) voi  world = R @ local + t.
Cac part ten bat dau bang 'prim_' la khoi don gian ve them (nhom dinh hinh, pin mat troi, bang tai...).
"""
import numpy as np

AX = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}


def vec(a):
    return np.array(AX[a] if isinstance(a, str) else a, dtype=float)


def rot(ax, ay):
    """R voi cot = anh cua truc X, Y, Z cuc bo trong he the gioi (Z = X x Y)."""
    X = vec(ax); X /= np.linalg.norm(X)
    Y = vec(ay); Y = Y - X * (X @ Y); Y /= np.linalg.norm(Y)
    return np.column_stack([X, Y, np.cross(X, Y)])


INST = []          # (name, R, t, color)
PRIMS = {}         # name -> ('box', (lx,ly,lz)) | ('cyl', (d, L))

COL = {
    'black': (0.12, 0.12, 0.12), 'red': (0.85, 0.1, 0.1), 'white': (0.92, 0.92, 0.92),
    'blue': (0.1, 0.25, 0.85), 'green': (0.05, 0.4, 0.2), 'alu': (0.2, 0.2, 0.22),
    'solar': (0.15, 0.17, 0.3), 'yellow': (0.95, 0.8, 0.1), 'grey': (0.6, 0.6, 0.6),
    'lgreen': (0.3, 0.85, 0.3),
}


def place(name, ax, ay, a_loc, a_world, color='black'):
    R = rot(ax, ay)
    t = np.asarray(a_world, float) - R @ np.asarray(a_loc, float)
    INST.append((name, R, t, color))
    return R, t


def xf(R, t, p):
    return R @ np.asarray(p, float) + t


def box(lx, ly, lz, center, color='alu', ax='+x', ay='+y'):
    """Hop chu nhat lx*ly*lz (theo truc cuc bo) dat tam tai center."""
    name = 'prim_box_%gx%gx%g' % (lx, ly, lz)
    PRIMS[name] = ('box', (lx, ly, lz))
    return place(name, ax, ay, (lx / 2, ly / 2, lz / 2), center, color)


def cyl(d, L, center, axis, color='black'):
    """Tru tron duong kinh d, dai L, truc theo 'axis', tam tai center."""
    name = 'prim_cyl_%gx%g' % (d, L)
    PRIMS[name] = ('cyl', (d, L))
    A = vec(axis); A /= np.linalg.norm(A)
    helper = np.array([1, 0, 0]) if abs(A[0]) < 0.9 else np.array([0, 0, 1])
    X = np.cross(helper, A); X /= np.linalg.norm(X)
    Y = np.cross(A, X)
    return place(name, X, Y, (0, 0, L / 2), center, color)


def extr_between(p0, p1, center_off=(0, 0, 0)):
    """Thanh nhom dinh hinh 2020 noi 2 diem."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    d = (p1 - p0) / L
    helper = np.array([0, 0, 1]) if abs(d[2]) < 0.9 else np.array([1, 0, 0])
    Y = np.cross(helper, d); Y /= np.linalg.norm(Y)
    name = 'prim_box_%gx20x20' % round(L)
    PRIMS[name] = ('box', (round(L), 20, 20))
    return place(name, d, Y, (round(L) / 2, 10, 10), (p0 + p1) / 2, 'alu')


# ---------------------------------------------------------------- thong so chinh
R_WHEEL = 69.0
HUB = np.array([-110.0, 0, 225.0])        # truc xoay rocker (2 ben than)
BODY_X = (-260.0, 120.0)
BODY_HALF_Y = 150.0
BODY_Z = (165.0, 275.0)
DECK = BODY_Z[1] + 10                      # mat tren khung


def wheel_unit(xc, yc, s):
    """Banh xe + moay-o + nap + motor. s=+1 ben trai, -1 ben phai. Mat ngoai huong ra ngoai."""
    c = (xc, yc, R_WHEEL)
    ay = '-z' if s > 0 else '+z'                   # de Z cuc bo = s*y (ra ngoai)
    place('6x_Wheel', '+x', ay, (0, 0, 40.5), c)
    place('6x_wheel_hub', '+x', ay, (0, 0, 40.5), c)
    place('6x_Wheel_hub_cap', '+x', ay, (0, 0, 40.5), c)
    # nap o bi va vo motor ap vao mat trong banh, Z cuc bo huong vao trong
    ay_in = '+z' if s > 0 else '-z'
    place('6x_Motor_bearing_cap', '+x', ay_in, (97.5, 100, 0), (xc, yc - s * 40.5, R_WHEEL))
    place('6x_Motor_cover', '+x', ay_in, (97.5, 100, 0), (xc, yc - s * 47.5, R_WHEEL))
    place('6xtru_dong_co', '+x', ay_in, (6, 10, 0), (xc + 22, yc - s * 47.5, R_WHEEL))
    cyl(37, 60, (xc, yc - s * 10, R_WHEEL), (0, 1, 0), 'grey')       # motor giam toc


def side(s):
    """Dung ben TRAI cua rocker-bogie; ben phai sinh bang mirror_right()."""
    assert s > 0
    hy = BODY_HALF_Y
    hz = HUB[2]; hx = HUB[0]
    WY = 235.0                                   # tam banh xe theo y
    # --- tam gan hub tren than + hub xoay (Z cuc bo -> +y, ra ngoai)
    place('1x_Suspension_hub_mount_left', '-x', '+z', (95.7, 111.9, 0), (hx, hy, hz))
    place('2x_Hub', '-x', '+z', (92, -55, 0), (hx, hy + 20, hz))
    place('2x_Suspension_hub_ring', '-x', '+z', (0, 0, 0), (hx, hy + 20, hz))
    place('2x_Lever_bearing_upper_rear', '-x', '+z', (97.5, 100, 0), (hx, hy + 58, hz))

    # --- tay don sau (hub -> banh sau): y 215..248
    Rr, tr = place('1x_Rear_lever_left', '-x', '+z', (23, 135, 0), (hx, 215, hz))
    rear_servo = xf(Rr, tr, (165, 52, 16.5))

    # --- tay don giua (hub -> truc bogie): Z cuc bo -> -y, y 248..288
    Rm, tm = place('1x_Middle_lever_left', '+x', '+z', (2, 150, 40), (hx, 248, hz))
    bogie = xf(Rm, tm, (195, 48, 0))            # y = 288

    # --- o bi tai truc bogie
    place('1x_Front_bearing_mount_left', '-x', '+z', (97.5, 100, 0), bogie)
    place('1x_Lever_bearing_upper_front_left', '-x', '+z', (97.5, 100, 0), bogie + [0, 23, 0])
    place('4x_Lever_bearing_lower', '-x', '+z', (97.5, 100, 0), (bogie[0], 242, bogie[2]))

    # --- tay don truoc (bogie -> banh truoc): Z cuc bo -> -y, canh tay y 251..268
    Rf, tf = place('1x_Front_lever_left', '+x', '+z', (14, 97, 0), (bogie[0], 268, bogie[2]))
    front_servo = xf(Rf, tf, (175, 97, 32))

    # --- banh giua: gia motor giua tu truc bogie xuong
    d = np.array([-0.82, 0, -0.57])
    mid_c = bogie + d * 128
    place('2x_Middle_motor_mount', (0, 1, 0), d, (-15, -60, 17), (bogie[0], 215, bogie[2]))
    wheel_unit(mid_c[0], WY, 1)

    # --- banh goc: servo lai + gia motor + banh
    for sv in (rear_servo, front_servo):
        box(40, 20, 38, (sv[0], sv[1], sv[2]), 'black')                        # servo lai
        place('4x_Motor_mount', '-z', '+y', (120, 95, 17), (sv[0], WY - 50, R_WHEEL))
        wheel_unit(sv[0], WY, 1)
    return bogie


_BBOX = {}


def bbox(name):
    if name not in _BBOX:
        if name.startswith('prim_'):
            kind, dims = PRIMS[name]
            if kind == 'box':
                _BBOX[name] = (np.zeros(3), np.array(dims, float))
            else:
                r = dims[0] / 2
                _BBOX[name] = (np.array([-r, -r, 0.]), np.array([r, r, dims[1]]))
        else:
            import preview
            P = preview.load(preview.stl_path(name)).reshape(-1, 3)
            _BBOX[name] = (P.min(0), P.max(0))
    return _BBOX[name]


def mirror_right(i0, i1):
    """Sinh ben phai bang doi xung qua mat y=0 cho cac instance INST[i0:i1].
    Part co cap _left/_right: dung part _right (doi xung theo truc cuc bo da kiem tra).
    Part dung chung: lat theo truc cuc bo song song voi x (giu mat ngoai huong ra ngoai)."""
    M = np.diag([1., -1., 1.])
    for name, R, t, col in list(INST[i0:i1]):
        if name.endswith('_left'):
            rname = name[:-5] + '_right'
            if 'Front_lever' in name:              # doi xung theo Y cuc bo
                k = 1; c = bbox(name)[0][1] + bbox(rname)[1][1]
            else:                                  # doi xung theo X cuc bo
                k = 0; mn, mx = bbox(rname); c = mn[0] + mx[0]
        else:
            rname = name
            k = int(np.argmax(np.abs(R[0, :])))   # truc cuc bo gan voi phuong x
            mn, mx = bbox(name); c = mn[k] + mx[k]
        F = np.eye(3); F[k, k] = -1
        cv = np.zeros(3); cv[k] = c
        R2 = M @ R @ F
        t2 = M @ t - R2 @ cv
        INST.append((rname, R2, t2, col))


def body():
    x0, x1 = BODY_X
    z0, z1 = BODY_Z
    for s in (1, -1):
        y = s * (BODY_HALF_Y - 10)
        for z in (z0 + 10, z1 - 10):
            extr_between((x0, y, z), (x1, y, z))
        for x in (x0 + 10, x1 - 10, HUB[0] - 80, HUB[0] + 80):
            extr_between((x, y, z0 + 20), (x, y, z1 - 20))
    for x in (x0 + 10, x1 - 10):
        for z in (z0 + 10, z1 - 10):
            extr_between((x, -BODY_HALF_Y + 20, z), (x, BODY_HALF_Y - 20, z))
    # tam san day va mat tren
    box(x1 - x0, 2 * BODY_HALF_Y - 40, 4, ((x0 + x1) / 2, 0, z0 + 2), 'black')
    box(170, 2 * BODY_HALF_Y - 40, 4, (x0 + 85, 0, z1 + 2), 'black')
    for s, L in ((1, 'left'), (-1, 'right')):
        place('2x_Side_angle', '+x', '+z', (320.8, -75, -10), (x0 + 15, s * (BODY_HALF_Y - 14), z0 + 55))
        place('2x_Rear_tube_mounting', '+y', '-x', (10, -40, -253.5), (x0 - 16, s * (BODY_HALF_Y - 40), z1 - 30))
        place('2x_Rear_bearing_mount', '+x', '+z', (97.5, 100, 0), (HUB[0], s * (BODY_HALF_Y - 20), HUB[2]))


def differential():
    """Thanh can bang (differential) tren nap than, noi 2 rocker."""
    z = DECK + 6
    xb = HUB[0]
    place('1x_Balancer_base', '+x', '+y', (95.8, 96.4, 0), (xb, 0, DECK))
    place('1x_Balancer_mount_2', '+x', '+y', (97.5, 100, 0), (xb, 0, DECK + 12))
    place('1x_Balancer_trucgiua_1', '+y', '-x', (94, 93.5, 0), (xb + 60, 0, DECK))
    place('1x_Balancer_mount_1', '+y', '-x', (95.8, 93.5, 0), (xb - 45, 60, DECK))
    place('1x_Balancer_mount_3', '+y', '-x', (97.4, 93.5, 0), (xb - 45, -60, DECK))
    zb = DECK + 40                                                             # cao do thanh can bang
    cyl(10, 380, (xb + 60, 0, zb), (0, 1, 0), 'grey')                        # thanh can bang ngang
    for s, L in ((1, 'left'), (-1, 'right')):
        # khoi trang 2 dau thanh (ban moi), thanh noi doc xuong rocker, tai rocker
        place('2x_balancer_moi_2', '+x', '+y', (18, 10, 37), (xb + 60, s * 180, zb), 'white')
        place('1x_rod_%s' % L, '+z', '+x' if s > 0 else '-x', (97.5, 100, 5), (xb + 60, s * 200, zb - 60))
        place('2x_Rocker', '+x', '+z', (92, -25, 40), (xb + 60, s * 215, HUB[2] + 5))
    for i, y in enumerate((-80, 0, 80)):
        place('3x_Bumper_mount', '+y', '+z', (0, 0, 0), (BODY_X[1] + 5, y, BODY_Z[0] + 30))
    for y in (-100, 100):
        place('2x_bumper_tip', '+x', '+y', (0, 0, 0), (BODY_X[1] + 10, y, BODY_Z[0] + 60))


def electronics():
    x0 = BODY_X[0]
    # hop sau (case) va nap
    place('1xbox_case_back', '+y', '-x', (125, 75, 0), (x0 - 75, 0, BODY_Z[0]))
    place('1xnap_box', '+y', '-x', (125, 2.5, 0), (x0 - 152, 0, BODY_Z[0] - 30))
    place('nap_box', '+y', '-x', (125, 2.5, 0), (x0 + 2.5, 0, BODY_Z[0] - 30))
    # hop pin (trang) tren cung
    place('1xhop_chua_pin', '+y', '-x', (100, 45, 0), (x0 - 70, 0, BODY_Z[0] + 95))
    box(110, 70, 25, (x0 - 70, 0, BODY_Z[0] + 220), 'blue')                  # bo sac NLMT
    place('gan_pin_nlmt_box', '+y', '-x', (35, 30, 0), (x0 - 160, 60, BODY_Z[0] + 95))
    place('Ga-che-man-hinh', '+y', '-x', (129.5, 15, 0), (x0 - 160, 0, BODY_Z[0] + 95))
    # den LED phia sau
    for y in (-70, 70):
        box(8, 80, 25, (x0 - 154, y, BODY_Z[0] + 50), 'white')
    # hop ESP32-CAM phia truoc
    place('box_esp_cam', '-y', '+x', (39.5, 30, 0), (BODY_X[1] - 40, 90, DECK))
    place('nap_box_esp_cam', '-y', '+x', (39.5, 39.5, 0), (BODY_X[1] - 40, 90, DECK + 80))
    box(60, 40, 15, (BODY_X[1] - 60, -95, DECK + 8), 'yellow')               # mach driver
    box(90, 60, 25, (x0 + 60, -90, DECK + 12), 'red')                         # hop mach do


def bins_and_sorter():
    # 2 thung chua rac (do) treo duoi than
    for x in (-160, -50):
        place('2xboxchua', '+y', '-x', (129.5, 50, 0), (x, 0, 35), 'red')
    # vach chia giua 2 thung
    place('chia_phan_loai_rac_new1', '+y', '-x', (45, 7, 0), (-105, 0, 45))
    # tam gat phan loai (servo quay) phia tren thung
    place('1XPHAN_LOAI_RAC_NEW', '+x', '+y', (105, 150, 0), (-105, 60, BODY_Z[0] + 5), 'blue')
    place('2xservo-laivitri1', '+x', '+y', (41.5, 19.75, 0), (-105, 60, BODY_Z[0] + 215))
    box(40, 20, 38, (-105, 60, BODY_Z[0] + 245), 'black')                   # servo gat


def conveyor():
    top = np.array([-10.0, 0, 330.0])          # dau tren bang tai (tren nap than)
    bot = np.array([440.0, 0, 95.0])           # dau duoi (sat choi)
    d = bot - top; L = float(np.linalg.norm(d)); u = d / L
    n = np.cross(u, [0, 1, 0]); n = -n if n[2] < 0 else n       # phap tuyen huong len
    mid = (top + bot) / 2
    # mat bang tai (xanh) va 2 thanh nhom ben
    name = 'prim_box_%gx180x30' % round(L)
    PRIMS[name] = ('box', (round(L), 180, 30))
    place(name, u, (0, 1, 0), (round(L) / 2, 90, 15), mid, 'green')
    for s in (1, -1):
        extr_between(top + [0, s * 105, -15], bot + [0, s * 105, -15])
        extr_between(top + [0, s * 105, -40], bot + [0, s * 105, -40])
    # 2 con lan dau/cuoi
    place('1xtruc_quay_quet', '+x', '+z', (21.1, 21.1, 93), top + [0, 0, -15], 'grey')
    INST[-1] = (INST[-1][0], rot('+x', '-y') @ np.eye(3), INST[-1][2], 'grey')
    Rr = rot('+x', (0, 0, -1)); Rr = rot((1, 0, 0), (0, 0, 1))
    for nm, p in (('1xtruc_quay_quet', top), ('1xtruc_quay_quet2', bot)):
        INST.pop() if nm == '1xtruc_quay_quet' else None
        R = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # Z cuc bo -> -y
        Lr = 186 if nm.endswith('quet') else 202
        t = p + [0, 0, -15] - R @ np.array([21.1, 21.1, Lr / 2])
        INST.append((nm, R, t, 'grey'))
    # gan bang tai (cleat) tren mat bang tai
    for i in range(20):
        p = top + u * (25 + i * (L - 50) / 19) + n * 17
        place('20xgan-bang-tai', u, (0, 1, 0), (4, 5, 40), p, 'green')
        INST[-1] = (INST[-1][0], rot(u, n) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T @ np.eye(3), INST[-1][2], 'lgreen')
    # thay bang dat dung huong: Z cuc bo (dai 80) theo truc y
    for k in range(1, 21):
        nm, R, t, c = INST[-k]
        R = np.column_stack([u, n, np.cross(u, n)])
        p = top + u * (25 + (20 - k) * (L - 50) / 19) + n * 17
        INST[-k] = (nm, R, p - R @ np.array([4, 0, 40]), 'lgreen')
    # thanh chong giua bang tai, keo cang bang tai
    place('1xtruc_chong_bang_tai', u, (0, 1, 0), (30, 93.2, 10), mid - n * 45, 'black')
    for s in (1, -1):
        place('1xkeo_bangtai', u, (0, 0, 1) if s > 0 else (0, 0, -1), (46, 13, 2.5), bot - u * 40 + [0, s * 118, -20], 'black')
        place('keo_bangtai', u, (0, 0, 1) if s > 0 else (0, 0, -1), (46, 13, 2.5), top + u * 40 + [0, s * 118, -20], 'black')
    # gia motor con lan tren, tam chan
    place('1xga-dong-co-quet-truc-1', '+x', '+y', (20.8, 35.5, 0), top + [0, 125, -170], 'black')
    place('1xga-dong-co-quet-truc-2', '+x', '-y', (20.8, 35.5, 0), top + [0, -125, -170], 'black')
    cyl(37, 60, top + [0, 160, -15], (0, 1, 0), 'grey')                       # motor bang tai
    place('1xtam_chan_nhua', '+x', '+y', (16.5, 75, 0), top + [-30, 0, -205], 'red')
    place('tam_chan_nhua', '+x', '+y', (16.5, 75, 0), top + [-30, 0, -205 + 0.5], 'red')
    INST.pop()                                                                 # trung, giu 1 tam
    place('1xhot-rac', '+x', '+y', (37, 27, 115), (bot[0] + 30, 0, 30), 'white')
    INST[-1] = (INST[-1][0], np.column_stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).astype(float).T.T, INST[-1][2], 'white')
    R = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)
    INST[-1] = ('1xhot-rac', R, np.array([bot[0] + 10, 0, 12]) - R @ np.array([37, 27, 115]), 'white')
    return top, bot


def brush(bot):
    c = np.array([bot[0] + 95, 0, 55.0])        # tam choi quet
    cyl(100, 190, c, (0, 1, 0), 'blue')                                        # choi long xanh
    place('1xtruc_quet_kieu_moi', '+x', '-z', (4, 4, 116), c, 'grey')
    INST[-1] = ('1xtruc_quet_kieu_moi', np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float),
                c - np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float) @ np.array([4, 4, 116]), 'grey')
    for s in (1, -1):
        ay = '-z' if s > 0 else '+z'
        place('2xDau_quet_01', '+x', ay, (29, 29, 0 if s > 0 else 23), c + [0, s * 100, 0], 'white')
        place('2xga-dong-co-quet', '+x', '+z', (20.8, 10, 30), c + [-10, s * 128, 0], 'white')
        place('plug-choi-quet', '+x', '+y', (5, 5, 0), c + [0, s * 95, 45], 'white')
    place('1xDau_quet_02', '-x', '+y', (104, 24, 11.5), c + [0, 118, 5], 'white')
    INST[-1] = ('1xDau_quet_02', rot('-x', '-z'), c + [0, 118, 5] - rot('-x', '-z') @ np.array([104, 24, 11.5]), 'white')
    place('1xDau_quet_02-2', '-x', '+z', (104, 24, 11.5), c + [0, -118, 5], 'white')
    # khung trang noi choi voi bang tai
    for s in (1, -1):
        box(130, 20, 15, ((bot[0] + c[0]) / 2 - 10, s * 118, 25), 'white')
    box(20, 256, 15, (bot[0] - 20, 0, 25), 'white')
    for s in (1, -1):
        box(25, 10, 30, (c[0] + 55, s * 118, 40), 'yellow')                   # tam phan quang


def solar():
    z0 = DECK
    for x in (BODY_X[0] + 15, BODY_X[1] - 25):
        for s in (1, -1):
            # duong cong chu S nam trong mat phang y-z (nhin tu truoc), chan ra ngoai
            place('4xgia-do-nlmt-new-cong', (0, -s, 0), '+z', (62, 2, 25), (x, s * (BODY_HALF_Y - 5), z0), 'red')
    zp = z0 + 225
    for x in (BODY_X[0] + 15, BODY_X[1] - 25):
        place('tru_20_nlmt', '+y', '-x', (25, 100, 10), (x, 0, zp - 10), 'red')
    place('4xtru_20_nlmt', '+x', '+y', (25, 57.9, 10), ((BODY_X[0] + BODY_X[1]) / 2, 0, zp - 10), 'red')
    box(430, 330, 25, ((BODY_X[0] + BODY_X[1]) / 2 - 10, 0, zp + 12), 'solar')         # tam pin mat troi
    for x in (BODY_X[0] - 10, BODY_X[1] - 10):
        for s in (1, -1):
            place('6x_Solar_panel_mount', '+x', '+z', (1.25, -20, 0), (x, s * 165, zp), 'red')


def build():
    INST.clear(); PRIMS.clear()
    i0 = len(INST)
    side(1)
    mirror_right(i0, len(INST))
    body()
    differential()
    electronics()
    bins_and_sorter()
    top, bot = conveyor()
    brush(bot)
    solar()
    return INST, PRIMS


if __name__ == '__main__':
    inst, prims = build()
    from collections import Counter
    c = Counter(n for n, *_ in inst)
    print(len(inst), 'instances,', len(c), 'unique parts,', len(prims), 'primitives')
    for k, v in sorted(c.items()):
        if not k.startswith('prim_'):
            print(' ', v, k)
