"""Xuat robot thanh 1 file HTML xem 3D (WebGL2, khong can thu vien/mang).

Hinh hoc: moi loai chi tiet luu 1 lan (dinh han, toa do int16 luong tu hoa, chi so uint16),
moi ban dat la 1 ma tran 3x4 + mau + cum. Du lieu gzip + base64 nhung thang vao HTML.
"""
import os, json, gzip, base64, struct
import numpy as np
import layout, preview

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(preview.ROOT, "WEB_3D")
TEMPLATE = os.path.join(HERE, "web_template.html")

WHEEL_KEYS = ("6x_Wheel", "6x_wheel_hub", "6x_Wheel_hub_cap", "6x_Motor_bearing_cap",
              "6x_Motor_cover", "6xtru_dong_co", "prim_cyl_37x60")


def label(n):
    """Ten de doc cho cac khoi ve them (prim_)."""
    fixed = {"prim_cyl_100x190": "Chổi quét", "prim_cyl_37x60": "Động cơ giảm tốc",
             "prim_cyl_10x380": "Thanh cân bằng", "prim_box_40x20x38": "Servo",
             "prim_box_430x330x25": "Tấm pin mặt trời", "prim_box_110x70x25": "Bộ sạc năng lượng mặt trời",
             "prim_box_60x40x15": "Mạch driver", "prim_box_90x60x25": "Hộp mạch điều khiển",
             "prim_box_8x80x25": "Đèn LED", "prim_box_25x10x30": "Tấm phản quang"}
    if n in fixed: return fixed[n] + " (vẽ thêm)"
    if n.startswith("prim_box_") and n.endswith("x20x20"):
        return "Nhôm định hình 2020 – %s mm (vẽ thêm)" % n.split("_")[2].split("x")[0]
    if n.startswith("prim_box_") and n.endswith("x180x30"): return "Mặt băng tải (vẽ thêm)"
    if n.startswith("prim_box_"): return "Tấm/khối %s mm (vẽ thêm)" % n[9:]
    return n


def tagged_instances():
    """Chay lai trinh tu cua layout.build() va gan ten cum cho tung instance."""
    layout.INST.clear(); layout.PRIMS.clear()
    tags = []

    def run(group, fn):
        i0 = len(layout.INST); out = fn(); tags.extend([group] * (len(layout.INST) - i0)); return out

    i0 = len(layout.INST)
    layout.side(1)
    layout.mirror_right(i0, len(layout.INST))
    tags.extend(["Hệ treo rocker-bogie"] * (len(layout.INST) - i0))
    run("Khung thân", layout.body)
    run("Thanh cân bằng & cản", layout.differential)
    run("Hộp điện tử & pin", layout.electronics)
    run("Thùng rác & phân loại", layout.bins_and_sorter)
    top, bot = run("Băng tải", layout.conveyor)
    run("Cụm chổi quét", lambda: layout.brush(bot))
    run("Pin mặt trời", layout.solar)
    inst = list(layout.INST)
    for k, (name, *_ ) in enumerate(inst):
        if tags[k] == "Hệ treo rocker-bogie" and name.startswith(WHEEL_KEYS):
            tags[k] = "Bánh xe & động cơ"
    # kiem tra trung voi layout.build()
    ref, _ = layout.build()
    assert [i[0] for i in ref] == [i[0] for i in inst]
    return inst, tags


def main():
    inst, tags = tagged_instances()
    preview.ensure_prims(layout.PRIMS)
    names = []
    for n, *_ in inst:
        if n not in names: names.append(n)
    blob = bytearray(); parts = []
    for n in names:
        src = preview.stl_path(n)
        if n == "2x_Middle_motor_mount":
            src = os.path.join(preview.ROOT, "SW_BUILD", "fixed_stl", n + ".STL")
        T = preview.load(src).reshape(-1, 3)
        key = np.round(T, 2)
        V, inv = np.unique(key, axis=0, return_inverse=True)
        F = inv.reshape(-1, 3)
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        assert len(V) < 65536, n
        mn, mx = V.min(0), V.max(0)
        scale = np.maximum(mx - mn, 1e-6) / 65534.0
        Q = np.round((V - mn) / scale - 32767).astype(np.int16)
        while len(blob) % 4: blob.append(0)
        voff = len(blob); blob += Q.tobytes()
        while len(blob) % 4: blob.append(0)
        ioff = len(blob); blob += F.astype(np.uint16).tobytes()
        parts.append({"name": n, "label": label(n), "nv": int(len(V)), "ni": int(F.size), "vo": voff, "io": ioff,
                      "min": [round(float(v) + 32767 * float(s), 5) for v, s in zip(mn, scale)],
                      "scale": [float(s) for s in scale],
                      "size": [round(float(v), 1) for v in (mx - mn)]})
    pidx = {n: i for i, n in enumerate(names)}
    instances = []
    for (n, R, t, col), g in zip(inst, tags):
        m = np.hstack([R, t[:, None]])
        instances.append({"p": pidx[n], "m": [round(float(v), 5) for v in m.ravel()],
                          "c": [round(c, 3) for c in layout.COL[col]], "g": g})
    meta = {"parts": parts, "inst": instances,
            "groups": ["Hệ treo rocker-bogie", "Bánh xe & động cơ", "Khung thân", "Thanh cân bằng & cản",
                       "Hộp điện tử & pin", "Thùng rác & phân loại", "Băng tải", "Cụm chổi quét", "Pin mặt trời"]}
    data_b64 = base64.b64encode(gzip.compress(bytes(blob), 9)).decode()
    html = open(TEMPLATE, encoding="utf-8").read()
    html = html.replace("/*__META__*/null", json.dumps(meta, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("__DATA_B64__", data_b64)
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "robot_3d.html")
    open(out, "w", encoding="utf-8").write(html)
    print("saved", out, "%.1f MB" % (os.path.getsize(out) / 1e6), "| parts", len(parts), "| instances", len(instances),
          "| tris", sum(p["ni"] for p in parts) // 3)


if __name__ == "__main__":
    main()
