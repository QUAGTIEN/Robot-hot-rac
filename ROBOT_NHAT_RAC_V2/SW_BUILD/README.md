# Bản lắp ráp SolidWorks – Robot nhặt rác

- `ROBOT_NHAT_RAC.SLDASM`: file lắp ráp toàn robot, gồm 196 component.
- `parts/`: các file STL đã chuyển thành `.SLDPRT` (khối đặc dạng lưới, không có tham số).
- `prim_stl/`: các khối vẽ thêm vì thư mục gốc không có, gồm nhôm định hình 2020, tấm pin mặt trời, mặt băng tải, chổi, động cơ, servo, hộp mạch.
- `fixed_stl/`: lưới `2x_Middle_motor_mount` đã làm sạch. Bản gốc làm SolidWorks bị treo khi nhập.
- `images/`: ảnh xuất từ SolidWorks.

## Dựng lại
```
cd SW_BUILD/scripts
python import_stl.py        # STL -> SLDPRT (bỏ qua file đã có)
python build_assembly.py    # tạo ROBOT_NHAT_RAC.SLDASM theo layout.py
python preview.py out.png   # xem trước bố trí, không cần SolidWorks
```
Mọi vị trí nằm trong `layout.py`, đơn vị mm, trục x hướng tiến, y sang trái, z lên trên. Muốn sửa vị trí chi tiết nào thì sửa số trong file đó rồi chạy lại `build_assembly.py`.

## Giới hạn
- Vị trí được **ước lượng từ ảnh**, không có số đo thật. Sai số có thể vài chục mm.
- Các chi tiết đặt cố định, chưa có ràng buộc (mate), nên hệ treo chưa chuyển động được.
- Không dùng các file trùng hoặc bản cũ: `2x_balancer_tip` (đã có `balancer_moi_2` thay thế), `2xilife_drooloop_v5` (không thấy trong ảnh), `40x-gan-bang-tai` / `40xgan-bang-tai` (dùng `20xgan-bang-tai`), `truc_quay_day_rut`, `1xtam_chan_nhua` / `tam_chan_nhua` (chỉ dùng 1 bản).
