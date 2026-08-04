from django.contrib.auth.hashers import make_password
from django.db import migrations


def normalize_and_seed(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User')
    HocKy = apps.get_model('HTKT', 'HocKy')
    HocPhan = apps.get_model('HTKT', 'HocPhan')
    KyThi = apps.get_model('HTKT', 'KyThi')
    PhongThi = apps.get_model('HTKT', 'PhongThi')
    GiangVien = apps.get_model('HTKT', 'GiangVien')
    LopHanhChinh = apps.get_model('HTKT', 'LopHanhChinh')
    LopHocPhan = apps.get_model('HTKT', 'LopHocPhan')
    SinhVien = apps.get_model('HTKT', 'SinhVien')
    SinhVienDuThi = apps.get_model('HTKT', 'SinhVienDuThi')
    TuiBaiThi = apps.get_model('HTKT', 'TuiBaiThi')
    TuiPhach = apps.get_model('HTKT', 'TuiPhach')
    MaPhach = apps.get_model('HTKT', 'MaPhach')
    PhanCongChamThi = apps.get_model('HTKT', 'PhanCongChamThi')
    PhanCongCoiThi = apps.get_model('HTKT', 'PhanCongCoiThi')

    for group_name in ['Thukycoithi', 'ThuKyCoiThi', 'KhaoThi', 'Chuyenvienhethong', 'ChuyenVienHeThong', 'Giangvien', 'GiangVien']:
        Group.objects.get_or_create(name=group_name)

    user_group_pairs = {
        'VNUK': 'Thukycoithi',
        'Thukycoithi': 'Thukycoithi',
        'khaothi': 'KhaoThi',
        'KhaoThi': 'KhaoThi',
        'Chuyenvienhethong': 'Chuyenvienhethong',
        'GV005': 'Giangvien',
        'Giangvien': 'Giangvien',
    }
    for username, group_name in user_group_pairs.items():
        user, _ = User.objects.get_or_create(username=username, defaults={'is_active': True})
        user.password = make_password('123456789012')
        user.save(update_fields=['password'])
        user.groups.add(Group.objects.get(name=group_name))

    HocKy.objects.filter(ma_hoc_ky='HK2_2025_2026').update(
        ten_hoc_ky='Học kỳ II',
        nam_hoc='2025-2026',
        trang_thai='Đang áp dụng',
    )
    HocPhan.objects.filter(ma_hoc_phan='ENG1010').update(ten_hoc_phan='Tiếng Anh cơ bản', so_tin_chi=3)
    KyThi.objects.filter(ma_ky_thi='KT_HK2_2025_2026').update(
        ten_ky_thi='Kỳ thi học kỳ II năm học 2025-2026',
        trang_thai='Đã tổ chức',
    )
    PhongThi.objects.filter(ma_phong__startswith='A').update(
        loai_phong='Phòng học',
        vi_tri='A',
        trang_thai='Đang sử dụng',
    )

    staff_names = {
        'GV001': 'Cán bộ coi thi 1',
        'GV002': 'Cán bộ coi thi 2',
        'GV003': 'Cán bộ coi thi 3',
        'GV004': 'Cán bộ coi thi 4',
        'GV005': 'Võ Đăng Bình',
        'GV006': 'Nguyễn Ly Na',
    }
    gv005_user = User.objects.filter(username='GV005').first()
    for ma_gv, ho_ten in staff_names.items():
        defaults = {'ho_ten': ho_ten, 'don_vi': 'VN-UK', 'sdt': f'0900000{ma_gv[-3:]}'}
        if ma_gv == 'GV005' and gv005_user:
            defaults['user_id'] = gv005_user.id
        GiangVien.objects.update_or_create(ma_giang_vien=ma_gv, defaults=defaults)

    LopHanhChinh.objects.update_or_create(
        ma_lop='49K14.1',
        defaults={'ten_lop': '49K14.1', 'nganh': 'Công nghệ thông tin'},
    )
    LopHocPhan.objects.update_or_create(
        ma_lop_hp='LHP_ENG1010_01',
        defaults={'hoc_phan_id': 'ENG1010', 'hoc_ky_id': 'HK2_2025_2026', 'giang_vien_id': 'GV005'},
    )

    students = [
        ('231121514156', 'Võ Văn Việt'),
        ('231121514132', 'Võ Đăng Bình'),
        ('231121514101', 'Nguyễn Ly Na'),
        ('231121514102', 'Trần Minh Anh'),
        ('231121514103', 'Lê Gia Hân'),
    ]
    for ma_sv, ho_ten in students:
        SinhVien.objects.update_or_create(ma_sinh_vien=ma_sv, defaults={'ho_ten': ho_ten, 'lop_id': '49K14.1'})

    PhanCongCoiThi.objects.filter(ca_thi__ma_ca_thi__startswith='CT0105ENG1010').update(
        vai_tro='Cán bộ coi thi',
        diem_danh='Đã điểm danh',
    )

    TuiBaiThi.objects.update_or_create(
        ma_tui_bai_thi='TBT_ENG1010_001',
        defaults={'ca_thi_id': 'CT0105ENG101001', 'so_luong_bai': 5, 'trang_thai_tui': 'Đã tạo túi bài'},
    )
    TuiPhach.objects.update_or_create(
        ma_tui_phach='TP_ENG1010_001',
        defaults={'tui_bai_thi_id': 'TBT_ENG1010_001', 'so_luong_bai': 5, 'mat_khau': '123456', 'trang_thai_tui': 'Chưa hồi phách'},
    )
    PhanCongChamThi.objects.update_or_create(
        ma_phan_cong='PCCT_ENG1010_001',
        defaults={'tui_phach_id': 'TP_ENG1010_001', 'giang_vien_id': 'GV005', 'loai_cham': 'Chấm lần 1', 'trang_thai': 'Đã phân công'},
    )

    phach_rows = [
        ('MP001', 'DT001', 'P001'),
        ('MP002', 'DT002', 'P002'),
        ('MP003', 'DT003', 'P003'),
        ('MP004', 'DT004', 'P004'),
        ('MP005', 'DT005', 'P005'),
    ]
    for ma_phach, ma_du_thi, so_phach in phach_rows:
        if SinhVienDuThi.objects.filter(ma_du_thi=ma_du_thi).exists():
            MaPhach.objects.update_or_create(
                ma_phach=ma_phach,
                defaults={'tui_phach_id': 'TP_ENG1010_001', 'du_thi_id': ma_du_thi, 'so_phach': so_phach, 'trang_thai': 'Chưa hồi phách'},
            )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('HTKT', '0012_nhapdiemcuoiky_uniq_nhap_diem_cuoi_ky_ma_phach'),
    ]

    operations = [
        migrations.RunPython(normalize_and_seed, noop_reverse),
    ]
