from datetime import date, datetime, time

from django.contrib.auth.hashers import make_password
from django.db import migrations


PASSWORD = '123456789012'


def seed_extended_demo_data(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User')
    HocKy = apps.get_model('HTKT', 'HocKy')
    HocPhan = apps.get_model('HTKT', 'HocPhan')
    KyThi = apps.get_model('HTKT', 'KyThi')
    PhongThi = apps.get_model('HTKT', 'PhongThi')
    GiangVien = apps.get_model('HTKT', 'GiangVien')
    LopHanhChinh = apps.get_model('HTKT', 'LopHanhChinh')
    LopHocPhan = apps.get_model('HTKT', 'LopHocPhan')
    PhienBanCotDiem = apps.get_model('HTKT', 'PhienBanCotDiem')
    CauHinhCotDiemT = apps.get_model('HTKT', 'CauHinhCotDiemT')
    CauHinhCotDiemC = apps.get_model('HTKT', 'CauHinhCotDiemC')
    HanNhapDiemTp = apps.get_model('HTKT', 'HanNhapDiemTp')
    DangKyLopHp = apps.get_model('HTKT', 'DangKyLopHp')
    SinhVien = apps.get_model('HTKT', 'SinhVien')
    LichThiHp = apps.get_model('HTKT', 'LichThiHp')
    CaThiHp = apps.get_model('HTKT', 'CaThiHp')
    PhanCongCoiThi = apps.get_model('HTKT', 'PhanCongCoiThi')
    SinhVienDuThi = apps.get_model('HTKT', 'SinhVienDuThi')
    CauHinhViPhamQuyChe = apps.get_model('HTKT', 'CauHinhViPhamQuyChe')
    BienBanViPham = apps.get_model('HTKT', 'BienBanViPham')
    BienBanBanGiao = apps.get_model('HTKT', 'BienBanBanGiao')
    TuiBaiThi = apps.get_model('HTKT', 'TuiBaiThi')
    TuiPhach = apps.get_model('HTKT', 'TuiPhach')
    MaPhach = apps.get_model('HTKT', 'MaPhach')
    PhanCongChamThi = apps.get_model('HTKT', 'PhanCongChamThi')

    groups = {
        'thuky': Group.objects.get_or_create(name='Thukycoithi')[0],
        'khaothi': Group.objects.get_or_create(name='KhaoThi')[0],
        'hethong': Group.objects.get_or_create(name='Chuyenvienhethong')[0],
        'giangvien': Group.objects.get_or_create(name='Giangvien')[0],
    }
    users = {
        'thuky_demo': groups['thuky'],
        'khaothi_demo': groups['khaothi'],
        'hethong_demo': groups['hethong'],
        'gv_binh': groups['giangvien'],
        'gv_lana': groups['giangvien'],
        'gv_minh': groups['giangvien'],
    }
    for username, group in users.items():
        user, _ = User.objects.get_or_create(username=username, defaults={'is_active': True})
        user.password = make_password(PASSWORD)
        user.is_active = True
        user.save(update_fields=['password', 'is_active'])
        user.groups.add(group)

    HocKy.objects.update_or_create(
        ma_hoc_ky='HK1_2026_2027',
        defaults={'ten_hoc_ky': 'Học kỳ I', 'nam_hoc': '2026-2027', 'trang_thai': 'Đang áp dụng'},
    )
    HocKy.objects.update_or_create(
        ma_hoc_ky='HK2_2025_2026',
        defaults={'ten_hoc_ky': 'Học kỳ II', 'nam_hoc': '2025-2026', 'trang_thai': 'Đã kết thúc'},
    )

    courses = [
        ('ENG1010', 'Tiếng Anh cơ bản', 3),
        ('CS1010', 'Nhập môn lập trình', 3),
        ('MATH1020', 'Toán rời rạc', 3),
        ('BUS2010', 'Quản trị học', 2),
    ]
    for ma_hp, ten_hp, tin_chi in courses:
        HocPhan.objects.update_or_create(ma_hoc_phan=ma_hp, defaults={'ten_hoc_phan': ten_hp, 'so_tin_chi': tin_chi})

    teacher_defs = [
        ('GV005', 'Võ Đăng Bình', 'gv_binh'),
        ('GV006', 'Nguyễn Ly Na', 'gv_lana'),
        ('GV007', 'Trần Hoàng Minh', 'gv_minh'),
        ('GV008', 'Lê Thị Thu Hà', None),
        ('GV009', 'Phạm Quốc Huy', None),
        ('GV010', 'Đặng Mai Phương', None),
    ]
    for ma_gv, ho_ten, username in teacher_defs:
        defaults = {'ho_ten': ho_ten, 'don_vi': 'VN-UK', 'sdt': f'0900000{ma_gv[-3:]}'}
        if username:
            defaults['user_id'] = User.objects.get(username=username).id
        GiangVien.objects.update_or_create(ma_giang_vien=ma_gv, defaults=defaults)

    classes = [
        ('49K14.1', 'Công nghệ thông tin'),
        ('49K14.2', 'Công nghệ thông tin'),
        ('49K15.1', 'Khoa học dữ liệu'),
    ]
    for ma_lop, nganh in classes:
        LopHanhChinh.objects.update_or_create(ma_lop=ma_lop, defaults={'ten_lop': ma_lop, 'nganh': nganh})

    lhp_defs = [
        ('LHP_ENG1010_01', 'ENG1010', 'HK2_2025_2026', 'GV005'),
        ('LHP_CS1010_01', 'CS1010', 'HK1_2026_2027', 'GV005'),
        ('LHP_MATH1020_01', 'MATH1020', 'HK1_2026_2027', 'GV006'),
        ('LHP_BUS2010_01', 'BUS2010', 'HK1_2026_2027', 'GV007'),
    ]
    for ma_lhp, ma_hp, ma_hk, ma_gv in lhp_defs:
        LopHocPhan.objects.update_or_create(
            ma_lop_hp=ma_lhp,
            defaults={'hoc_phan_id': ma_hp, 'hoc_ky_id': ma_hk, 'giang_vien_id': ma_gv},
        )

    for index, (ma_hp, _, _) in enumerate(courses, start=1):
        version_id = f'PB_DEMO_{ma_hp}'
        PhienBanCotDiem.objects.update_or_create(
            ma_phien_ban=version_id,
            defaults={
                'hoc_phan_id': ma_hp,
                'ten_phien_ban': f'Cấu hình điểm {ma_hp}',
                'thoi_gian_ap_dung': datetime(2026, 1, 1, 0, 0),
                'trang_thai': 'Đang áp dụng',
            },
        )
        CauHinhCotDiemT.objects.update_or_create(
            ma_cot_diem_tp=f'TP_DEMO_{index}_01',
            defaults={'phien_ban_id': version_id, 'ten_cot_diem': 'Chuyên cần', 'trong_so': 10, 'mo_ta': 'Điểm chuyên cần'},
        )
        CauHinhCotDiemT.objects.update_or_create(
            ma_cot_diem_tp=f'TP_DEMO_{index}_02',
            defaults={'phien_ban_id': version_id, 'ten_cot_diem': 'Giữa kỳ', 'trong_so': 30, 'mo_ta': 'Điểm giữa kỳ'},
        )
        CauHinhCotDiemC.objects.update_or_create(
            ma_cot_diem_ck=f'CK_DEMO_{index}',
            defaults={'phien_ban_id': version_id, 'trong_so': 60, 'mo_ta': 'Điểm cuối kỳ'},
        )

    HanNhapDiemTp.objects.update_or_create(
        ma_han_diem_tp='HNTP_DEMO_2026',
        defaults={
            'hoc_ky_id': 'HK1_2026_2027',
            'thoi_gian_bat_dau': datetime(2026, 1, 1, 0, 0),
            'thoi_gian_ket_thuc': datetime(2026, 12, 31, 23, 59),
            'trang_thai': 'Tự động',
        },
    )

    student_names = [
        'Nguyễn Minh Anh', 'Trần Gia Bảo', 'Lê Khánh Chi', 'Phạm Đức Duy', 'Hoàng Ngọc Hà',
        'Võ Quang Hưng', 'Đặng Mai Khanh', 'Bùi Nhật Linh', 'Đỗ Hải Nam', 'Trương Yến Nhi',
        'Ngô Minh Quân', 'Huỳnh Thảo Vy', 'Lâm Quốc Việt', 'Phan Tuấn Kiệt', 'Mai Thanh Tâm',
        'Nguyễn Hoài An', 'Trần Phương Thảo', 'Lê Anh Khoa', 'Phạm Gia Hân', 'Vũ Đức Long',
        'Đinh Bảo Ngọc', 'Cao Minh Triết', 'Tạ Kim Ngân', 'Hồ Thiên Phúc', 'Lý Bảo Trâm',
        'Nguyễn Nhật Huy', 'Trần Ngọc Mai', 'Lê Hoàng Nam', 'Phạm Thanh Tú', 'Võ Hải Yến',
    ]
    for index, ho_ten in enumerate(student_names, start=1):
        ma_sv = f'DEMOSV{index:03d}'
        lop_id = classes[(index - 1) % len(classes)][0]
        SinhVien.objects.update_or_create(ma_sinh_vien=ma_sv, defaults={'ho_ten': ho_ten, 'lop_id': lop_id})
        for lhp_index, (ma_lhp, _, _, _) in enumerate(lhp_defs, start=1):
            if (index + len(ma_lhp)) % 2 == 0 or ma_lhp == 'LHP_CS1010_01':
                DangKyLopHp.objects.update_or_create(
                    ma_dang_ky=f'DKD{lhp_index:02d}{index:03d}',
                    defaults={'sinh_vien_id': ma_sv, 'lop_hp_id': ma_lhp, 'phien_ban_id': f'PB_DEMO_{LopHocPhan.objects.get(ma_lop_hp=ma_lhp).hoc_phan_id}'},
                )

    KyThi.objects.update_or_create(
        ma_ky_thi='KT_DEMO_2026',
        defaults={
            'ten_ky_thi': 'Kỳ thi kết thúc học phần năm học 2026-2027',
            'hoc_ky_id': 'HK1_2026_2027',
            'trang_thai': 'Đang tổ chức',
            'ngay_bat_dau': date(2026, 8, 10),
            'ngay_ket_thuc': date(2026, 8, 20),
        },
    )

    for building in ['A', 'B']:
        for floor in [2, 3, 4]:
            for room in [1, 2]:
                ma_phong = f'{building}{floor}0{room}'
                PhongThi.objects.update_or_create(
                    ma_phong=ma_phong,
                    defaults={'ten_phong': ma_phong, 'loai_phong': 'Phòng học', 'suc_chua': 35, 'vi_tri': building, 'trang_thai': 'Đang sử dụng'},
                )

    exam_defs = [
        ('CS1010', date(2026, 8, 10), 'A201'),
        ('CS1010', date(2026, 8, 10), 'A202'),
        ('MATH1020', date(2026, 8, 11), 'A301'),
        ('MATH1020', date(2026, 8, 11), 'A302'),
        ('BUS2010', date(2026, 8, 12), 'B201'),
        ('BUS2010', date(2026, 8, 12), 'B202'),
    ]
    for index, (ma_hp, ngay_thi, ma_phong) in enumerate(exam_defs, start=1):
        ma_lich = f'LT_DEMO_{ma_hp}_{index:02d}'
        LichThiHp.objects.update_or_create(
            ma_lich_thi=ma_lich,
            defaults={'ky_thi_id': 'KT_DEMO_2026', 'hoc_phan_id': ma_hp, 'ngay_thi': ngay_thi, 'so_luong_sv': 30},
        )
        ma_ca = f'CT_DEMO_{ma_hp}_{index:02d}'
        CaThiHp.objects.update_or_create(
            ma_ca_thi=ma_ca,
            defaults={'lich_thi_id': ma_lich, 'ten_ca': f'Ca thi {index}', 'gio_bat_dau': time(7, 30), 'gio_ket_thuc': time(9, 30), 'phong_id': ma_phong},
        )
        PhanCongCoiThi.objects.update_or_create(
            ma_phan_cong=f'PCT_DEMO_{index:02d}_1',
            defaults={'ca_thi_id': ma_ca, 'giang_vien_id': 'GV008', 'vai_tro': 'Giám thị 1', 'diem_danh': 'Đã điểm danh' if index % 2 else 'Chưa điểm danh'},
        )
        PhanCongCoiThi.objects.update_or_create(
            ma_phan_cong=f'PCT_DEMO_{index:02d}_2',
            defaults={'ca_thi_id': ma_ca, 'giang_vien_id': 'GV009', 'vai_tro': 'Giám thị 2', 'diem_danh': 'Đã điểm danh'},
        )

    du_thi_count = 0
    course_to_exam = {
        'CS1010': 'CT_DEMO_CS1010_01',
        'MATH1020': 'CT_DEMO_MATH1020_03',
        'BUS2010': 'CT_DEMO_BUS2010_05',
    }
    for registration in DangKyLopHp.objects.filter(ma_dang_ky__startswith='DKD').order_by('ma_dang_ky'):
        ma_hp = registration.lop_hp.hoc_phan_id
        ca_thi_id = course_to_exam.get(ma_hp)
        if not ca_thi_id:
            continue
        du_thi_count += 1
        status = 'Đã dự thi'
        diem_danh = 'Đã dự thi'
        reason = ''
        if du_thi_count in [4, 9, 14, 19]:
            status = 'Vắng thi'
            diem_danh = 'Vắng thi'
            reason = 'Không có mặt tại phòng thi'
        ma_du_thi = f'DEMODT{du_thi_count:03d}'
        SinhVienDuThi.objects.update_or_create(
            ma_du_thi=ma_du_thi,
            defaults={
                'dang_ky_id': registration.ma_dang_ky,
                'ca_thi_id': ca_thi_id,
                'so_bao_danh': f'SBD{du_thi_count:03d}',
                'dieu_kien_du_thi': 'Đủ điều kiện',
                'diem_danh': diem_danh,
                'ly_do_vang_thi': reason,
                'trang_thai': status,
            },
        )

    CauHinhViPhamQuyChe.objects.update_or_create(
        ma_cau_hinh_vi_pham='VP_DEMO_01',
        defaults={'ten_vi_pham': 'Sử dụng điện thoại trong giờ thi', 'muc_xu_phat_tuyet_doi': '0', 'muc_xu_phat_tuong_doi': '', 'mo_ta': 'Đình chỉ bài thi'},
    )
    CauHinhViPhamQuyChe.objects.update_or_create(
        ma_cau_hinh_vi_pham='VP_DEMO_02',
        defaults={'ten_vi_pham': 'Trao đổi bài', 'muc_xu_phat_tuong_doi': '50', 'muc_xu_phat_tuyet_doi': '', 'mo_ta': 'Trừ 50% điểm bài thi'},
    )
    for idx, ma_du_thi in enumerate(['DEMODT005', 'DEMODT012'], start=1):
        if SinhVienDuThi.objects.filter(ma_du_thi=ma_du_thi).exists():
            BienBanViPham.objects.update_or_create(
                ma_bien_ban=f'BBVP_DEMO_{idx:02d}',
                defaults={'du_thi_id': ma_du_thi, 'noi_dung': 'Sử dụng tài liệu không được phép', 'cau_hinh_vi_pham_id': 'VP_DEMO_01', 'tang_vat_vi_pham': 'Tài liệu giấy'},
            )

    for index, ma_ca in enumerate(course_to_exam.values(), start=1):
        BienBanBanGiao.objects.update_or_create(
            ma_bien_ban=f'BBBG_DEMO_{index:02d}',
            defaults={
                'ca_thi_id': ma_ca,
                'sl_vang_thi': SinhVienDuThi.objects.filter(ca_thi_id=ma_ca, diem_danh='Vắng thi').count(),
                'sl_du_thi': SinhVienDuThi.objects.filter(ca_thi_id=ma_ca).exclude(diem_danh='Vắng thi').count(),
                'diem_cham_khong_cho_thi': 0,
                'khien_trach': 0,
                'canh_cao': 0,
                'dinh_chi': 0,
                'xu_ly_khac': '',
                'cho_thuoc_tai_cho': 0,
                'di_benh_vien_van_thi': 0,
                'di_benh_vien_bo_thi': 0,
                'so_luong_bai_thi': SinhVienDuThi.objects.filter(ca_thi_id=ma_ca).exclude(diem_danh='Vắng thi').count(),
                'so_luong_to_giay_thi': 60,
                'so_luong_bai_thi_that_lac': 0,
                'su_co_thi_may': '',
            },
        )

    for bag_index, (ma_hp, ma_ca, ma_gv) in enumerate([
        ('CS1010', 'CT_DEMO_CS1010_01', 'GV005'),
        ('MATH1020', 'CT_DEMO_MATH1020_03', 'GV006'),
        ('BUS2010', 'CT_DEMO_BUS2010_05', 'GV007'),
    ], start=1):
        ma_tui_bai = f'TBT_DEMO_{ma_hp}_01'
        ma_tui_phach = f'TP_DEMO_{ma_hp}_01'
        TuiBaiThi.objects.update_or_create(
            ma_tui_bai_thi=ma_tui_bai,
            defaults={'ca_thi_id': ma_ca, 'so_luong_bai': 10, 'trang_thai_tui': 'Đã tạo túi bài'},
        )
        TuiPhach.objects.update_or_create(
            ma_tui_phach=ma_tui_phach,
            defaults={'tui_bai_thi_id': ma_tui_bai, 'so_luong_bai': 10, 'mat_khau': '123456', 'trang_thai_tui': 'Chưa hồi phách'},
        )
        PhanCongChamThi.objects.update_or_create(
            ma_phan_cong=f'PCCT_D{bag_index:02d}',
            defaults={'tui_phach_id': ma_tui_phach, 'giang_vien_id': ma_gv, 'loai_cham': 'Chấm lần 1', 'trang_thai': 'Đã phân công'},
        )
        for idx, du_thi in enumerate(SinhVienDuThi.objects.filter(ca_thi_id=ma_ca).order_by('ma_du_thi')[:10], start=1):
            MaPhach.objects.update_or_create(
                ma_phach=f'MP_DEMO_{ma_hp}_{idx:03d}',
                defaults={'tui_phach_id': ma_tui_phach, 'du_thi_id': du_thi.ma_du_thi, 'so_phach': f'P{bag_index}{idx:03d}', 'trang_thai': 'Chưa hồi phách'},
            )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('HTKT', '0014_reset_demo_passwords'),
    ]

    operations = [
        migrations.RunPython(seed_extended_demo_data, noop_reverse),
    ]
