from datetime import date, time

from django.db import migrations


def seed_exam_sessions(apps, schema_editor):
    HocKy = apps.get_model('HTKT', 'HocKy')
    HocPhan = apps.get_model('HTKT', 'HocPhan')
    KyThi = apps.get_model('HTKT', 'KyThi')
    PhongThi = apps.get_model('HTKT', 'PhongThi')
    LichThiHp = apps.get_model('HTKT', 'LichThiHp')
    CaThiHp = apps.get_model('HTKT', 'CaThiHp')
    GiangVien = apps.get_model('HTKT', 'GiangVien')
    PhanCongCoiThi = apps.get_model('HTKT', 'PhanCongCoiThi')

    HocKy.objects.update_or_create(
        ma_hoc_ky='HK2_2025_2026',
        defaults={
            'ten_hoc_ky': 'Học kỳ II',
            'nam_hoc': '2025-2026',
            'trang_thai': 'Đang áp dụng',
        },
    )
    HocPhan.objects.update_or_create(
        ma_hoc_phan='ENG1010',
        defaults={'ten_hoc_phan': 'Tiếng Anh cơ bản', 'so_tin_chi': 3},
    )
    KyThi.objects.update_or_create(
        ma_ky_thi='KT_HK2_2025_2026',
        defaults={
            'ten_ky_thi': 'Kỳ thi học kỳ II năm học 2025-2026',
            'hoc_ky_id': 'HK2_2025_2026',
            'trang_thai': 'Đã tổ chức',
            'ngay_bat_dau': date(2026, 5, 1),
            'ngay_ket_thuc': date(2026, 5, 15),
        },
    )
    LichThiHp.objects.update_or_create(
        ma_lich_thi='LT_ENG1010_01052026',
        defaults={
            'ky_thi_id': 'KT_HK2_2025_2026',
            'hoc_phan_id': 'ENG1010',
            'ngay_thi': date(2026, 5, 1),
            'so_luong_sv': 300,
        },
    )

    for index, phong in enumerate(['A201', 'A202', 'A203', 'A204', 'A301', 'A302', 'A303', 'A304', 'A401', 'A402'], start=1):
        PhongThi.objects.update_or_create(
            ma_phong=phong,
            defaults={
                'ten_phong': phong,
                'loai_phong': 'Phòng học',
                'suc_chua': 30,
                'vi_tri': 'A',
                'trang_thai': 'Đang sử dụng',
            },
        )
        CaThiHp.objects.update_or_create(
            ma_ca_thi=f'CT0105ENG1010{index:02d}',
            defaults={
                'lich_thi_id': 'LT_ENG1010_01052026',
                'ten_ca': f'Ca {index}',
                'gio_bat_dau': time(7, 30),
                'gio_ket_thuc': time(9, 30),
                'phong_id': phong,
            },
        )

    for index in range(1, 5):
        GiangVien.objects.update_or_create(
            ma_giang_vien=f'GV{index:03d}',
            defaults={
                'ho_ten': f'Cán bộ coi thi {index}',
                'don_vi': 'VN-UK',
                'sdt': f'090000000{index}',
            },
        )

    for ca_index in range(1, 11):
        for gv_index in range(1, 3):
            PhanCongCoiThi.objects.update_or_create(
                ma_phan_cong=f'PC{ca_index:02d}{gv_index:02d}',
                defaults={
                    'ca_thi_id': f'CT0105ENG1010{ca_index:02d}',
                    'giang_vien_id': f'GV{gv_index:03d}',
                    'vai_tro': 'Cán bộ coi thi',
                    'diem_danh': 'Đã điểm danh',
                },
            )


def remove_seed_exam_sessions(apps, schema_editor):
    PhanCongCoiThi = apps.get_model('HTKT', 'PhanCongCoiThi')
    CaThiHp = apps.get_model('HTKT', 'CaThiHp')
    LichThiHp = apps.get_model('HTKT', 'LichThiHp')
    PhongThi = apps.get_model('HTKT', 'PhongThi')
    KyThi = apps.get_model('HTKT', 'KyThi')
    HocPhan = apps.get_model('HTKT', 'HocPhan')
    HocKy = apps.get_model('HTKT', 'HocKy')
    GiangVien = apps.get_model('HTKT', 'GiangVien')

    PhanCongCoiThi.objects.filter(ma_phan_cong__startswith='PC').delete()
    CaThiHp.objects.filter(ma_ca_thi__startswith='CT0105ENG1010').delete()
    LichThiHp.objects.filter(ma_lich_thi='LT_ENG1010_01052026').delete()
    PhongThi.objects.filter(ma_phong__in=['A201', 'A202', 'A203', 'A204', 'A301', 'A302', 'A303', 'A304', 'A401', 'A402']).delete()
    KyThi.objects.filter(ma_ky_thi='KT_HK2_2025_2026').delete()
    HocPhan.objects.filter(ma_hoc_phan='ENG1010').delete()
    HocKy.objects.filter(ma_hoc_ky='HK2_2025_2026').delete()
    GiangVien.objects.filter(ma_giang_vien__startswith='GV').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('HTKT', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_exam_sessions, remove_seed_exam_sessions),
    ]
