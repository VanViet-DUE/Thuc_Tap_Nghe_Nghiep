from datetime import date, datetime, time

from django.contrib.auth.hashers import make_password
from django.db import migrations


PASSWORD = '123456789012'


def reset_requested_demo_data(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User')
    HocKy = apps.get_model('HTKT', 'HocKy')
    HocPhan = apps.get_model('HTKT', 'HocPhan')
    KyThi = apps.get_model('HTKT', 'KyThi')
    PhongThi = apps.get_model('HTKT', 'PhongThi')
    LopHanhChinh = apps.get_model('HTKT', 'LopHanhChinh')
    SinhVien = apps.get_model('HTKT', 'SinhVien')
    GiangVien = apps.get_model('HTKT', 'GiangVien')
    LopHocPhan = apps.get_model('HTKT', 'LopHocPhan')
    PhienBanCotDiem = apps.get_model('HTKT', 'PhienBanCotDiem')
    CauHinhCotDiemT = apps.get_model('HTKT', 'CauHinhCotDiemT')
    CauHinhCotDiemC = apps.get_model('HTKT', 'CauHinhCotDiemC')
    DangKyLopHp = apps.get_model('HTKT', 'DangKyLopHp')
    DiemThanhPhan = apps.get_model('HTKT', 'DiemThanhPhan')
    DiemThi = apps.get_model('HTKT', 'DiemThi')
    HanNhapDiemTp = apps.get_model('HTKT', 'HanNhapDiemTp')
    LichThiHp = apps.get_model('HTKT', 'LichThiHp')
    CaThiHp = apps.get_model('HTKT', 'CaThiHp')
    PhanCongCoiThi = apps.get_model('HTKT', 'PhanCongCoiThi')
    ThayDoiCoiThi = apps.get_model('HTKT', 'ThayDoiCoiThi')
    SinhVienDuThi = apps.get_model('HTKT', 'SinhVienDuThi')
    CauHinhViPhamQuyChe = apps.get_model('HTKT', 'CauHinhViPhamQuyChe')
    BienBanViPham = apps.get_model('HTKT', 'BienBanViPham')
    BienBanBanGiao = apps.get_model('HTKT', 'BienBanBanGiao')
    TuiBaiThi = apps.get_model('HTKT', 'TuiBaiThi')
    TuiPhach = apps.get_model('HTKT', 'TuiPhach')
    MaPhach = apps.get_model('HTKT', 'MaPhach')
    NhapDiemCuoiKy = apps.get_model('HTKT', 'NhapDiemCuoiKy')
    PhanCongChamThi = apps.get_model('HTKT', 'PhanCongChamThi')
    PhieuGiaoNhan = apps.get_model('HTKT', 'PhieuGiaoNhan')
    ChiTietGiaoNhan = apps.get_model('HTKT', 'ChiTietGiaoNhan')
    DeThi = apps.get_model('HTKT', 'DeThi')
    NopDeThi = apps.get_model('HTKT', 'NopDeThi')
    RaSoatDe = apps.get_model('HTKT', 'RaSoatDe')
    DotInSao = apps.get_model('HTKT', 'DotInSao')
    NhatKyInSao = apps.get_model('HTKT', 'NhatKyInSao')
    BienBanGiamSat = apps.get_model('HTKT', 'BienBanGiamSat')

    for model in [
        NhapDiemCuoiKy,
        DiemThi,
        DiemThanhPhan,
        ChiTietGiaoNhan,
        PhieuGiaoNhan,
        PhanCongChamThi,
        MaPhach,
        TuiPhach,
        TuiBaiThi,
        BienBanBanGiao,
        BienBanViPham,
        CauHinhViPhamQuyChe,
        SinhVienDuThi,
        ThayDoiCoiThi,
        PhanCongCoiThi,
        CaThiHp,
        LichThiHp,
        BienBanGiamSat,
        NhatKyInSao,
        DotInSao,
        RaSoatDe,
        NopDeThi,
        DeThi,
        DangKyLopHp,
        HanNhapDiemTp,
        CauHinhCotDiemT,
        CauHinhCotDiemC,
        PhienBanCotDiem,
        LopHocPhan,
        SinhVien,
        LopHanhChinh,
        KyThi,
        PhongThi,
        HocPhan,
        HocKy,
        GiangVien,
    ]:
        model.objects.all().delete()

    User.objects.exclude(is_superuser=True).delete()
    Group.objects.all().delete()

    groups = {
        name: Group.objects.create(name=name)
        for name in ['Thukycoithi', 'KhaoThi', 'Chuyenvienhethong', 'Giangvien']
    }
    account_groups = {
        'thuky_demo': 'Thukycoithi',
        'khaothi_demo': 'KhaoThi',
        'hethong_demo': 'Chuyenvienhethong',
        'gv_demo': 'Giangvien',
    }
    for username, group_name in account_groups.items():
        user = User.objects.create(username=username, password=make_password(PASSWORD), is_active=True)
        user.groups.add(groups[group_name])

    HocKy.objects.create(
        ma_hoc_ky='HK1_2026_2027',
        ten_hoc_ky='Học kỳ I',
        nam_hoc='2026-2027',
        trang_thai='Đang áp dụng',
    )
    KyThi.objects.create(
        ma_ky_thi='KT_HK1_2026',
        ten_ky_thi='Kỳ thi học kỳ I năm học 2026-2027',
        hoc_ky_id='HK1_2026_2027',
        trang_thai='Đang tổ chức',
        ngay_bat_dau=date(2026, 8, 10),
        ngay_ket_thuc=date(2026, 8, 20),
    )

    HocPhan.objects.create(ma_hoc_phan='MIS1003', ten_hoc_phan='Cơ sở dữ liệu', so_tin_chi=3)
    HocPhan.objects.create(ma_hoc_phan='MIS2003', ten_hoc_phan='Lập trình Web', so_tin_chi=3)

    GiangVien.objects.create(
        ma_giang_vien='GV001',
        user_id=User.objects.get(username='gv_demo').id,
        ho_ten='Nguyễn Văn Giảng',
        don_vi='VN-UK',
        sdt='0900000001',
    )

    LopHanhChinh.objects.create(ma_lop='49K14.1', ten_lop='49K14.1', nganh='Hệ thống thông tin quản lý')
    LopHanhChinh.objects.create(ma_lop='49K14.2', ten_lop='49K14.2', nganh='Hệ thống thông tin quản lý')

    LopHocPhan.objects.create(ma_lop_hp='LHP_MIS1003_01', hoc_phan_id='MIS1003', hoc_ky_id='HK1_2026_2027', giang_vien_id='GV001')
    LopHocPhan.objects.create(ma_lop_hp='LHP_MIS2003_01', hoc_phan_id='MIS2003', hoc_ky_id='HK1_2026_2027', giang_vien_id='GV001')

    for course_id in ['MIS1003', 'MIS2003']:
        version_id = f'PB_{course_id}'
        PhienBanCotDiem.objects.create(
            ma_phien_ban=version_id,
            hoc_phan_id=course_id,
            ten_phien_ban=f'Cấu hình điểm {course_id}',
            thoi_gian_ap_dung=datetime(2026, 1, 1, 0, 0),
            trang_thai='Đang áp dụng',
        )
        CauHinhCotDiemT.objects.create(ma_cot_diem_tp=f'TP_{course_id}_01', phien_ban_id=version_id, ten_cot_diem='Chuyên cần', trong_so=10, mo_ta='Điểm chuyên cần')
        CauHinhCotDiemT.objects.create(ma_cot_diem_tp=f'TP_{course_id}_02', phien_ban_id=version_id, ten_cot_diem='Giữa kỳ', trong_so=30, mo_ta='Điểm giữa kỳ')
        CauHinhCotDiemC.objects.create(ma_cot_diem_ck=f'CK_{course_id}', phien_ban_id=version_id, trong_so=60, mo_ta='Điểm cuối kỳ')

    HanNhapDiemTp.objects.create(
        ma_han_diem_tp='HNTP_HK1_2026',
        hoc_ky_id='HK1_2026_2027',
        thoi_gian_bat_dau=datetime(2026, 1, 1, 0, 0),
        thoi_gian_ket_thuc=datetime(2026, 12, 31, 23, 59),
        trang_thai='Tự động',
    )

    student_names = [
        'Nguyễn Minh Anh',
        'Trần Gia Bảo',
        'Lê Khánh Chi',
        'Phạm Đức Duy',
        'Hoàng Ngọc Hà',
        'Võ Quang Hưng',
        'Đặng Mai Khanh',
        'Bùi Nhật Linh',
        'Đỗ Hải Nam',
        'Trương Yến Nhi',
        'Ngô Minh Quân',
        'Huỳnh Thảo Vy',
        'Lâm Quốc Việt',
        'Phan Tuấn Kiệt',
        'Mai Thanh Tâm',
    ]
    for index, name in enumerate(student_names, start=1):
        SinhVien.objects.create(
            ma_sinh_vien=f'SV{index:03d}',
            ho_ten=name,
            lop_id='49K14.1' if index <= 8 else '49K14.2',
        )

    for index in range(1, 11):
        DangKyLopHp.objects.create(
            ma_dang_ky=f'DK_MIS1003_{index:03d}',
            sinh_vien_id=f'SV{index:03d}',
            lop_hp_id='LHP_MIS1003_01',
            phien_ban_id='PB_MIS1003',
        )
    for order, student_index in enumerate(range(6, 16), start=1):
        DangKyLopHp.objects.create(
            ma_dang_ky=f'DK_MIS2003_{order:03d}',
            sinh_vien_id=f'SV{student_index:03d}',
            lop_hp_id='LHP_MIS2003_01',
            phien_ban_id='PB_MIS2003',
        )

    for room in ['A201', 'A202', 'A203', 'A204']:
        PhongThi.objects.create(
            ma_phong=room,
            ten_phong=room,
            loai_phong='Phòng học',
            suc_chua=35,
            vi_tri='A',
            trang_thai='Đang sử dụng',
        )

    LichThiHp.objects.create(ma_lich_thi='LT_MIS1003_01', ky_thi_id='KT_HK1_2026', hoc_phan_id='MIS1003', ngay_thi=date(2026, 8, 10), so_luong_sv=10)
    LichThiHp.objects.create(ma_lich_thi='LT_MIS2003_01', ky_thi_id='KT_HK1_2026', hoc_phan_id='MIS2003', ngay_thi=date(2026, 8, 11), so_luong_sv=10)
    CaThiHp.objects.create(ma_ca_thi='CT_MIS1003_01', lich_thi_id='LT_MIS1003_01', ten_ca='Ca thi MIS1003', gio_bat_dau=time(7, 30), gio_ket_thuc=time(9, 30), phong_id='A201')
    CaThiHp.objects.create(ma_ca_thi='CT_MIS2003_01', lich_thi_id='LT_MIS2003_01', ten_ca='Ca thi MIS2003', gio_bat_dau=time(13, 30), gio_ket_thuc=time(15, 30), phong_id='A202')

    for index, ca_id in enumerate(['CT_MIS1003_01', 'CT_MIS2003_01'], start=1):
        PhanCongCoiThi.objects.create(ma_phan_cong=f'PCT{index:02d}01', ca_thi_id=ca_id, giang_vien_id='GV001', vai_tro='Giám thị 1', diem_danh='Đã điểm danh')
        PhanCongCoiThi.objects.create(ma_phan_cong=f'PCT{index:02d}02', ca_thi_id=ca_id, giang_vien_id='GV001', vai_tro='Giám thị 2', diem_danh='Chưa điểm danh')

    for index in range(1, 11):
        SinhVienDuThi.objects.create(
            ma_du_thi=f'DT_MIS1003_{index:03d}',
            dang_ky_id=f'DK_MIS1003_{index:03d}',
            ca_thi_id='CT_MIS1003_01',
            so_bao_danh=f'MIS1{index:03d}',
            dieu_kien_du_thi='Đủ điều kiện',
            diem_danh='Vắng thi' if index == 3 else 'Đã dự thi',
            ly_do_vang_thi='Không có mặt tại phòng thi' if index == 3 else '',
            trang_thai='Vắng thi' if index == 3 else 'Đã dự thi',
        )
    for index in range(1, 11):
        SinhVienDuThi.objects.create(
            ma_du_thi=f'DT_MIS2003_{index:03d}',
            dang_ky_id=f'DK_MIS2003_{index:03d}',
            ca_thi_id='CT_MIS2003_01',
            so_bao_danh=f'MIS2{index:03d}',
            dieu_kien_du_thi='Đủ điều kiện',
            diem_danh='Vắng thi' if index == 5 else 'Đã dự thi',
            ly_do_vang_thi='Có đơn xin phép' if index == 5 else '',
            trang_thai='Vắng thi' if index == 5 else 'Đã dự thi',
        )

    TuiBaiThi.objects.create(ma_tui_bai_thi='TBT_MIS1003_01', ca_thi_id='CT_MIS1003_01', so_luong_bai=10, trang_thai_tui='Đã tạo túi bài')
    TuiPhach.objects.create(ma_tui_phach='TP_MIS1003_01', tui_bai_thi_id='TBT_MIS1003_01', so_luong_bai=10, mat_khau='123456', trang_thai_tui='Chưa hồi phách')
    PhanCongChamThi.objects.create(ma_phan_cong='PCCT_MIS1003_01', tui_phach_id='TP_MIS1003_01', giang_vien_id='GV001', loai_cham='Chấm lần 1', trang_thai='Đã phân công')
    for index in range(1, 11):
        MaPhach.objects.create(
            ma_phach=f'MP_MIS1003_{index:03d}',
            tui_phach_id='TP_MIS1003_01',
            du_thi_id=f'DT_MIS1003_{index:03d}',
            so_phach=f'P{index:03d}',
            trang_thai='Chưa hồi phách',
        )

    BienBanBanGiao.objects.create(ma_bien_ban='BBBG_MIS1003', ca_thi_id='CT_MIS1003_01', sl_vang_thi=1, sl_du_thi=9, diem_cham_khong_cho_thi=0, khien_trach=0, canh_cao=0, dinh_chi=0, xu_ly_khac='', cho_thuoc_tai_cho=0, di_benh_vien_van_thi=0, di_benh_vien_bo_thi=0, so_luong_bai_thi=9, so_luong_to_giay_thi=18, so_luong_bai_thi_that_lac=0, su_co_thi_may='')
    BienBanBanGiao.objects.create(ma_bien_ban='BBBG_MIS2003', ca_thi_id='CT_MIS2003_01', sl_vang_thi=1, sl_du_thi=9, diem_cham_khong_cho_thi=0, khien_trach=0, canh_cao=0, dinh_chi=0, xu_ly_khac='', cho_thuoc_tai_cho=0, di_benh_vien_van_thi=0, di_benh_vien_bo_thi=0, so_luong_bai_thi=9, so_luong_to_giay_thi=0, so_luong_bai_thi_that_lac=0, su_co_thi_may='')

    CauHinhViPhamQuyChe.objects.create(ma_cau_hinh_vi_pham='VP001', ten_vi_pham='Sử dụng tài liệu trong giờ thi', muc_xu_phat_tuong_doi='', muc_xu_phat_tuyet_doi='0', mo_ta='Đình chỉ bài thi')
    CauHinhViPhamQuyChe.objects.create(ma_cau_hinh_vi_pham='VP002', ten_vi_pham='Trao đổi bài', muc_xu_phat_tuong_doi='50', muc_xu_phat_tuyet_doi='', mo_ta='Trừ 50% điểm bài thi')
    BienBanViPham.objects.create(ma_bien_ban='BBVP001', du_thi_id='DT_MIS1003_004', noi_dung='Sử dụng tài liệu trong giờ thi', cau_hinh_vi_pham_id='VP001', tang_vat_vi_pham='Tài liệu giấy')


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('HTKT', '0015_seed_extended_demo_data'),
    ]

    operations = [
        migrations.RunPython(reset_requested_demo_data, noop_reverse),
    ]
