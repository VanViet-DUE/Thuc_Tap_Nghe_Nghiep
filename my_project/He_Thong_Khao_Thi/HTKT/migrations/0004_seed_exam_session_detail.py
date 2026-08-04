from django.db import migrations


def seed_exam_session_detail(apps, schema_editor):
    GiangVien = apps.get_model('HTKT', 'GiangVien')
    LopHanhChinh = apps.get_model('HTKT', 'LopHanhChinh')
    LopHocPhan = apps.get_model('HTKT', 'LopHocPhan')
    DangKyLopHp = apps.get_model('HTKT', 'DangKyLopHp')
    SinhVien = apps.get_model('HTKT', 'SinhVien')
    SinhVienDuThi = apps.get_model('HTKT', 'SinhVienDuThi')
    CauHinhViPhamQuyChe = apps.get_model('HTKT', 'CauHinhViPhamQuyChe')
    BienBanViPham = apps.get_model('HTKT', 'BienBanViPham')
    BienBanBanGiao = apps.get_model('HTKT', 'BienBanBanGiao')

    GiangVien.objects.update_or_create(
        ma_giang_vien='GV005',
        defaults={'ho_ten': 'Võ Đăng Bình', 'don_vi': 'VN-UK', 'sdt': '0900000005'},
    )
    GiangVien.objects.update_or_create(
        ma_giang_vien='GV006',
        defaults={'ho_ten': 'Nguyễn Ly Na', 'don_vi': 'VN-UK', 'sdt': '0900000006'},
    )
    LopHanhChinh.objects.update_or_create(
        ma_lop='49K14.1',
        defaults={'ten_lop': '49K14.1', 'nganh': 'Công nghệ thông tin'},
    )
    LopHocPhan.objects.update_or_create(
        ma_lop_hp='LHP_ENG1010_01',
        defaults={
            'hoc_phan_id': 'ENG1010',
            'hoc_ky_id': 'HK2_2025_2026',
            'giang_vien_id': 'GV005',
        },
    )

    students = [
        ('231121514156', 'Võ Văn Việt'),
        ('231121514132', 'Võ Đăng Bình'),
        ('231121514101', 'Nguyễn Ly Na'),
        ('231121514102', 'Trần Minh Anh'),
        ('231121514103', 'Lê Gia Hân'),
    ]
    for ma_sinh_vien, ho_ten in students:
        SinhVien.objects.update_or_create(
            ma_sinh_vien=ma_sinh_vien,
            defaults={'ho_ten': ho_ten, 'lop_id': '49K14.1'},
        )
        DangKyLopHp.objects.update_or_create(
            ma_dang_ky=f'DK_{ma_sinh_vien}',
            defaults={
                'sinh_vien_id': ma_sinh_vien,
                'lop_hp_id': 'LHP_ENG1010_01',
            },
        )

    du_thi_rows = [
        ('DT001', '231121514156', 'Vắng thi', 'Vắng thi', 'Không có mặt tại phòng thi'),
        ('DT002', '231121514132', 'Vắng thi', 'Vắng thi', 'Không có mặt tại phòng thi'),
        ('DT003', '231121514101', 'Đã dự thi', 'Đã dự thi', ''),
        ('DT004', '231121514102', 'Đã dự thi', 'Đã dự thi', ''),
        ('DT005', '231121514103', 'Đã dự thi', 'Đã dự thi', ''),
    ]
    for ma_du_thi, ma_sinh_vien, diem_danh, trang_thai, ly_do in du_thi_rows:
        SinhVienDuThi.objects.update_or_create(
            ma_du_thi=ma_du_thi,
            defaults={
                'dang_ky_id': f'DK_{ma_sinh_vien}',
                'ca_thi_id': 'CT0105ENG101001',
                'so_bao_danh': ma_sinh_vien[-4:],
                'dieu_kien_du_thi': 'Đủ điều kiện',
                'diem_danh': diem_danh,
                'trang_thai': trang_thai,
                'ly_do_vang_thi': ly_do,
            },
        )

    CauHinhViPhamQuyChe.objects.update_or_create(
        ma_cau_hinh_vi_pham='VP001',
        defaults={
            'ten_vi_pham': 'Xem tài liệu trong giờ thi',
            'muc_xu_phat_tuyet_doi': 'Đình chỉ thi',
            'mo_ta': 'Mang và sử dụng tài liệu trong phòng thi',
        },
    )
    CauHinhViPhamQuyChe.objects.update_or_create(
        ma_cau_hinh_vi_pham='VP002',
        defaults={
            'ten_vi_pham': 'Sử dụng điện thoại',
            'muc_xu_phat_tuyet_doi': 'Đình chỉ thi',
            'mo_ta': 'Sử dụng thiết bị điện tử trong giờ thi',
        },
    )
    BienBanViPham.objects.update_or_create(
        ma_bien_ban='BBVP001',
        defaults={
            'du_thi_id': 'DT001',
            'noi_dung': 'Xem tài liệu trong giờ thi',
            'cau_hinh_vi_pham_id': 'VP001',
            'tang_vat_vi_pham': 'Tài liệu giấy',
        },
    )
    BienBanViPham.objects.update_or_create(
        ma_bien_ban='BBVP002',
        defaults={
            'du_thi_id': 'DT002',
            'noi_dung': 'Sử dụng điện thoại',
            'cau_hinh_vi_pham_id': 'VP002',
            'tang_vat_vi_pham': '-',
        },
    )
    BienBanBanGiao.objects.update_or_create(
        ma_bien_ban='BBBG001',
        defaults={
            'ca_thi_id': 'CT0105ENG101001',
            'sl_vang_thi': 2,
            'sl_du_thi': 3,
            'diem_cham_khong_cho_thi': 0,
            'khien_trach': 0,
            'canh_cao': 0,
            'dinh_chi': 2,
            'xu_ly_khac': '-',
            'cho_thuoc_tai_cho': 0,
            'di_benh_vien_van_thi': 0,
            'di_benh_vien_bo_thi': 0,
            'so_luong_bai_thi': 3,
            'so_luong_to_giay_thi': 12,
            'so_luong_bai_thi_that_lac': 0,
            'su_co_thi_may': '-',
        },
    )


def remove_exam_session_detail_seed(apps, schema_editor):
    BienBanBanGiao = apps.get_model('HTKT', 'BienBanBanGiao')
    BienBanViPham = apps.get_model('HTKT', 'BienBanViPham')
    CauHinhViPhamQuyChe = apps.get_model('HTKT', 'CauHinhViPhamQuyChe')
    SinhVienDuThi = apps.get_model('HTKT', 'SinhVienDuThi')
    DangKyLopHp = apps.get_model('HTKT', 'DangKyLopHp')
    SinhVien = apps.get_model('HTKT', 'SinhVien')
    LopHocPhan = apps.get_model('HTKT', 'LopHocPhan')
    LopHanhChinh = apps.get_model('HTKT', 'LopHanhChinh')

    BienBanBanGiao.objects.filter(ma_bien_ban='BBBG001').delete()
    BienBanViPham.objects.filter(ma_bien_ban__in=['BBVP001', 'BBVP002']).delete()
    CauHinhViPhamQuyChe.objects.filter(ma_cau_hinh_vi_pham__in=['VP001', 'VP002']).delete()
    SinhVienDuThi.objects.filter(ma_du_thi__in=['DT001', 'DT002', 'DT003', 'DT004', 'DT005']).delete()
    DangKyLopHp.objects.filter(ma_dang_ky__startswith='DK_231121514').delete()
    SinhVien.objects.filter(ma_sinh_vien__startswith='231121514').delete()
    LopHocPhan.objects.filter(ma_lop_hp='LHP_ENG1010_01').delete()
    LopHanhChinh.objects.filter(ma_lop='49K14.1').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('HTKT', '0003_cauhinhviphamquyche_lophanhchinh_bienbanbangiao_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_exam_session_detail, remove_exam_session_detail_seed),
    ]
