from django.conf import settings
from django.db import models


class LopHanhChinh(models.Model):
    ma_lop = models.CharField(db_column='MaLop', max_length=20, primary_key=True)
    ten_lop = models.CharField(db_column='TenLop', max_length=100)
    nganh = models.CharField(db_column='Nganh', max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'LOP_HANH_CHINH'

    def __str__(self):
        return self.ten_lop


class SinhVien(models.Model):
    ma_sinh_vien = models.CharField(db_column='MaSinhVien', max_length=20, primary_key=True)
    ho_ten = models.CharField(db_column='HoTen', max_length=100)
    lop = models.ForeignKey(LopHanhChinh, models.DO_NOTHING, db_column='MaLop', blank=True, null=True)

    class Meta:
        db_table = 'SINH_VIEN'

    def __str__(self):
        return self.ho_ten


class GiangVien(models.Model):
    ma_giang_vien = models.CharField(db_column='MaGiangVien', max_length=20, primary_key=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, models.SET_NULL, db_column='UserId', blank=True, null=True)
    ho_ten = models.CharField(db_column='HoTen', max_length=100)
    don_vi = models.CharField(db_column='DonVi', max_length=100, blank=True, null=True)
    sdt = models.CharField(db_column='SDT', max_length=15, blank=True, null=True)

    class Meta:
        db_table = 'GIANG_VIEN'

    def __str__(self):
        return self.ho_ten


class HocKy(models.Model):
    ma_hoc_ky = models.CharField(db_column='MaHocky', max_length=20, primary_key=True)
    ten_hoc_ky = models.CharField(db_column='TenHocky', max_length=50, blank=True, null=True)
    nam_hoc = models.CharField(db_column='NamHoc', max_length=20, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'HOC_KY'

    def __str__(self):
        return f'{self.ten_hoc_ky} ({self.nam_hoc})'


class HocPhan(models.Model):
    ma_hoc_phan = models.CharField(db_column='MaHocPhan', max_length=20, primary_key=True)
    ten_hoc_phan = models.CharField(db_column='TenHocPhan', max_length=100)
    so_tin_chi = models.IntegerField(db_column='SoTinChi', blank=True, null=True)

    class Meta:
        db_table = 'HOC_PHAN'

    def __str__(self):
        return f'{self.ma_hoc_phan} - {self.ten_hoc_phan}'


class KyThi(models.Model):
    ma_ky_thi = models.CharField(db_column='MaKyThi', max_length=20, primary_key=True)
    ten_ky_thi = models.CharField(db_column='TenKyThi', max_length=100)
    hoc_ky = models.ForeignKey(HocKy, models.DO_NOTHING, db_column='MaHocky')
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)
    ngay_bat_dau = models.DateField(db_column='NgayBatDau', blank=True, null=True)
    ngay_ket_thuc = models.DateField(db_column='NgayKetThuc', blank=True, null=True)

    class Meta:
        db_table = 'KY_THI'

    def __str__(self):
        return self.ten_ky_thi


class PhongThi(models.Model):
    ma_phong = models.CharField(db_column='MaPhong', max_length=20, primary_key=True)
    ten_phong = models.CharField(db_column='TenPhong', max_length=50)
    loai_phong = models.CharField(db_column='LoaiPhong', max_length=50, blank=True, null=True)
    suc_chua = models.IntegerField(db_column='SucChua', blank=True, null=True)
    vi_tri = models.CharField(db_column='ViTri', max_length=100, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'PHONG_THI'

    def __str__(self):
        return self.ten_phong


class LopHocPhan(models.Model):
    ma_lop_hp = models.CharField(db_column='MaLopHP', max_length=20, primary_key=True)
    hoc_phan = models.ForeignKey(HocPhan, models.DO_NOTHING, db_column='MaHocPhan')
    hoc_ky = models.ForeignKey(HocKy, models.DO_NOTHING, db_column='MaHocky')
    giang_vien = models.ForeignKey(GiangVien, models.DO_NOTHING, db_column='MaGiangVien', blank=True, null=True)

    class Meta:
        db_table = 'LOP_HOC_PHAN'

    def __str__(self):
        return self.ma_lop_hp


class PhienBanCotDiem(models.Model):
    ma_phien_ban = models.CharField(db_column='MaPhienBan', max_length=20, primary_key=True)
    hoc_phan = models.ForeignKey(HocPhan, models.DO_NOTHING, db_column='MaHocPhan')
    ten_phien_ban = models.CharField(db_column='TenPhienBan', max_length=100, blank=True, null=True)
    thoi_gian_ap_dung = models.DateTimeField(db_column='ThoiGianApDung', blank=True, null=True)
    thoi_gian_ket_thuc = models.DateTimeField(db_column='ThoiGianKetThuc', blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'PHIEN_BAN_COT_DIEM'

    def __str__(self):
        return self.ten_phien_ban or self.ma_phien_ban


class CauHinhCotDiemT(models.Model):
    ma_cot_diem_tp = models.CharField(db_column='MaCotDiemTP', max_length=20, primary_key=True)
    phien_ban = models.ForeignKey(PhienBanCotDiem, models.DO_NOTHING, db_column='MaPhienBan', related_name='cot_diem_thanh_phan')
    ten_cot_diem = models.CharField(db_column='TenCotDiem', max_length=50, blank=True, null=True)
    trong_so = models.FloatField(db_column='TrongSo', blank=True, null=True)
    mo_ta = models.CharField(db_column='MoTa', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'CAU_HINH_COT_DIEM_T'

    def __str__(self):
        return self.ten_cot_diem or self.ma_cot_diem_tp


class CauHinhCotDiemC(models.Model):
    ma_cot_diem_ck = models.CharField(db_column='MaCotDiemCk', max_length=20, primary_key=True)
    phien_ban = models.ForeignKey(PhienBanCotDiem, models.DO_NOTHING, db_column='MaPhienBan', related_name='cot_diem_cuoi_ky')
    trong_so = models.FloatField(db_column='TrongSo', blank=True, null=True)
    mo_ta = models.CharField(db_column='MoTa', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'CAU_HINH_COT_DIEM_C'

    def __str__(self):
        return f'{self.ma_cot_diem_ck} ({self.trong_so}%)'


class DangKyLopHp(models.Model):
    ma_dang_ky = models.CharField(db_column='MaDangky', max_length=20, primary_key=True)
    sinh_vien = models.ForeignKey(SinhVien, models.DO_NOTHING, db_column='MaSinhVien')
    lop_hp = models.ForeignKey(LopHocPhan, models.DO_NOTHING, db_column='MaLopHP')
    phien_ban = models.ForeignKey(PhienBanCotDiem, models.DO_NOTHING, db_column='MaPhienBan', blank=True, null=True)
    diem_tong_ket = models.FloatField(db_column='DiemTongKet', blank=True, null=True)
    diem_he_4 = models.FloatField(db_column='DiemHe4', blank=True, null=True)

    class Meta:
        db_table = 'DANGKYLOPHP'

    def __str__(self):
        return self.ma_dang_ky


class DiemThanhPhan(models.Model):
    ma_diem_tp = models.CharField(db_column='MaDiemTP', max_length=20, primary_key=True)
    dang_ky = models.ForeignKey(DangKyLopHp, models.DO_NOTHING, db_column='MaDangky')
    cot_diem = models.ForeignKey(CauHinhCotDiemT, models.DO_NOTHING, db_column='MaCotDiem')
    diem = models.FloatField(db_column='Diem', blank=True, null=True)

    class Meta:
        db_table = 'DIEM_THANH_PHAN'
        constraints = [
            models.UniqueConstraint(fields=['dang_ky', 'cot_diem'], name='uniq_diem_thanh_phan_dang_ky_cot_diem')
        ]


class DiemThi(models.Model):
    ma_diem_thi = models.CharField(db_column='MaDiemThi', max_length=20, primary_key=True)
    dang_ky = models.ForeignKey(DangKyLopHp, models.DO_NOTHING, db_column='MaDangky')
    cot_diem_ck = models.ForeignKey(CauHinhCotDiemC, models.DO_NOTHING, db_column='MaCotDiemCk')
    diem = models.FloatField(db_column='Diem', blank=True, null=True)

    class Meta:
        db_table = 'DIEM_THI'
        constraints = [
            models.UniqueConstraint(fields=['dang_ky', 'cot_diem_ck'], name='uniq_diem_thi_dang_ky_cot_diem_ck')
        ]


class HanNhapDiemTp(models.Model):
    ma_han_diem_tp = models.CharField(db_column='MaHanDiemTP', max_length=20, primary_key=True)
    hoc_ky = models.ForeignKey(HocKy, models.DO_NOTHING, db_column='MaHocky')
    thoi_gian_bat_dau = models.DateTimeField(db_column='ThoiGianBatDau', blank=True, null=True)
    thoi_gian_ket_thuc = models.DateTimeField(db_column='ThoiGianKetThuc', blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'HAN_NHAP_DIEM_TP'


class DeThi(models.Model):
    ma_de_thi = models.CharField(db_column='MaDeThi', max_length=20, primary_key=True)
    hoc_phan = models.ForeignKey(HocPhan, models.DO_NOTHING, db_column='MaHocPhan')
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)
    ly_do_tu_choi = models.CharField(db_column='LyDoTuChoi', max_length=255, blank=True, null=True)
    ngay_duyet = models.DateField(db_column='NgayDuyet', blank=True, null=True)

    class Meta:
        db_table = 'DE_THI'


class NopDeThi(models.Model):
    ma_nop = models.CharField(db_column='MaNop', max_length=20, primary_key=True)
    de_thi = models.ForeignKey(DeThi, models.DO_NOTHING, db_column='MaDeThi')
    nguoi_nop = models.CharField(db_column='NguoiNop', max_length=100, blank=True, null=True)
    thoi_gian_nop = models.DateTimeField(db_column='ThoiGianNop', blank=True, null=True)
    tep_dinh_kem = models.CharField(db_column='TepDinhKem', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'NOP_DE_THI'


class RaSoatDe(models.Model):
    ma_ra_soat = models.CharField(db_column='MaRaSoat', max_length=20, primary_key=True)
    de_thi = models.ForeignKey(DeThi, models.DO_NOTHING, db_column='MaDeThi')
    nguoi_ra_soat = models.CharField(db_column='NguoiRaSoat', max_length=100, blank=True, null=True)
    ket_qua = models.CharField(db_column='KetQua', max_length=100, blank=True, null=True)
    nhan_ket = models.CharField(db_column='NhanKet', max_length=255, blank=True, null=True)
    ngay_ra_soat = models.DateField(db_column='NgayRaSoat', blank=True, null=True)

    class Meta:
        db_table = 'RA_SOAT_DE'


class LichThiHp(models.Model):
    ma_lich_thi = models.CharField(db_column='MaLichThi', max_length=20, primary_key=True)
    ky_thi = models.ForeignKey(KyThi, models.DO_NOTHING, db_column='MaKyThi')
    hoc_phan = models.ForeignKey(HocPhan, models.DO_NOTHING, db_column='MaHocPhan')
    ngay_thi = models.DateField(db_column='NgayThi')
    so_luong_sv = models.IntegerField(db_column='SoLuongSV', blank=True, null=True)

    class Meta:
        db_table = 'LICH_THI_HP'

    def __str__(self):
        return f'{self.hoc_phan} - {self.ngay_thi:%d/%m/%Y}'


class CaThiHp(models.Model):
    ma_ca_thi = models.CharField(db_column='MaCaThi', max_length=20, primary_key=True)
    lich_thi = models.ForeignKey(LichThiHp, models.DO_NOTHING, db_column='MaLichThi')
    ten_ca = models.CharField(db_column='TenCa', max_length=50, blank=True, null=True)
    gio_bat_dau = models.TimeField(db_column='GioBatDau')
    gio_ket_thuc = models.TimeField(db_column='GioKetThuc')
    phong = models.ForeignKey(PhongThi, models.DO_NOTHING, db_column='MaPhong')

    class Meta:
        db_table = 'CA_THI_HP'
        ordering = ['lich_thi__ngay_thi', 'gio_bat_dau', 'ma_ca_thi']

    def __str__(self):
        return self.ma_ca_thi


class DotInSao(models.Model):
    ma_dot_in_sao = models.CharField(db_column='MaDotinSao', max_length=20, primary_key=True)
    ca_thi = models.ForeignKey(CaThiHp, models.DO_NOTHING, db_column='MaCaThi')
    hoc_phan = models.ForeignKey(HocPhan, models.DO_NOTHING, db_column='MaHocPhan')
    ngay_in_du_kien = models.DateField(db_column='NgayinDukien', blank=True, null=True)
    so_luong_ban_in = models.IntegerField(db_column='SoLuongBanIn', blank=True, null=True)
    noi_in_sao = models.CharField(db_column='NoiInSao', max_length=100, blank=True, null=True)
    nguoi_giam_sat = models.CharField(db_column='NguoiGiamSat', max_length=100, blank=True, null=True)
    ghi_chu = models.CharField(db_column='GhiChu', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'DOT_IN_SAO'


class NhatKyInSao(models.Model):
    ma_nhat_ky = models.CharField(db_column='MaNhatKy', max_length=20, primary_key=True)
    dot_in_sao = models.ForeignKey(DotInSao, models.DO_NOTHING, db_column='MaDotinSao')
    thoi_gian = models.DateTimeField(db_column='ThoiGian', blank=True, null=True)
    nguoi_thuc_hien = models.CharField(db_column='NguoiThucHien', max_length=100, blank=True, null=True)
    nguoi_giam_sat = models.CharField(db_column='NguoiGiamSat', max_length=100, blank=True, null=True)
    so_ban_in = models.IntegerField(db_column='SoBanIn', blank=True, null=True)
    so_luong_niem_phong = models.IntegerField(db_column='SoLuongNiemPhong', blank=True, null=True)

    class Meta:
        db_table = 'NHAT_KY_IN_SAO'


class BienBanGiamSat(models.Model):
    ma_bien_ban = models.CharField(db_column='MaBienBan', max_length=20, primary_key=True)
    dot_in_sao = models.ForeignKey(DotInSao, models.DO_NOTHING, db_column='MaDotinSao')
    nguoi_xac_nhan = models.CharField(db_column='NguoiXacNhan', max_length=100, blank=True, null=True)
    ngay_xac_nhan = models.DateField(db_column='NgayXacNhan', blank=True, null=True)
    ghi_chu = models.CharField(db_column='GhiChu', max_length=255, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'BIEN_BAN_GIAM_SAT'


class PhanCongCoiThi(models.Model):
    ma_phan_cong = models.CharField(db_column='MaPhanCong', max_length=20, primary_key=True)
    ca_thi = models.ForeignKey(CaThiHp, models.DO_NOTHING, db_column='MaCaThi', related_name='phan_cong_coi_thi')
    giang_vien = models.ForeignKey(GiangVien, models.DO_NOTHING, db_column='MaGiangVien')
    vai_tro = models.CharField(db_column='VaiTro', max_length=50, blank=True, null=True)
    diem_danh = models.CharField(db_column='DiemDanh', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'PHAN_CONG_COI_THI'

    def __str__(self):
        return f'{self.ca_thi_id} - {self.giang_vien}'


class ThayDoiCoiThi(models.Model):
    ma_thay_doi = models.CharField(db_column='MaThayDoi', max_length=20, primary_key=True)
    phan_cong = models.ForeignKey(PhanCongCoiThi, models.DO_NOTHING, db_column='MaPhanCong')
    giang_vien = models.ForeignKey(GiangVien, models.DO_NOTHING, db_column='MaGiangVien')
    ly_do = models.CharField(db_column='LyDo', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'THAY_DOI_COI_THI'


class SinhVienDuThi(models.Model):
    ma_du_thi = models.CharField(db_column='MaDuThi', max_length=20, primary_key=True)
    dang_ky = models.ForeignKey(DangKyLopHp, models.DO_NOTHING, db_column='MaDangky')
    ca_thi = models.ForeignKey(CaThiHp, models.DO_NOTHING, db_column='MaCaThi', related_name='sinh_vien_du_thi')
    so_bao_danh = models.CharField(db_column='SoBaoDanh', max_length=20, blank=True, null=True)
    dieu_kien_du_thi = models.CharField(db_column='DieuKienDuThi', max_length=50, blank=True, null=True)
    diem_danh = models.CharField(db_column='DiemDanh', max_length=50, blank=True, null=True)
    ly_do_vang_thi = models.CharField(db_column='LyDoVangThi', max_length=255, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'SINHVIENDUTHI'

    def __str__(self):
        return self.ma_du_thi


class CauHinhViPhamQuyChe(models.Model):
    ma_cau_hinh_vi_pham = models.CharField(db_column='MaCauHinhViPham', max_length=20, primary_key=True)
    ten_vi_pham = models.CharField(db_column='TenViPham', max_length=100)
    muc_xu_phat_tuong_doi = models.CharField(db_column='MucXuPhatTuongDoi', max_length=100, blank=True, null=True)
    muc_xu_phat_tuyet_doi = models.CharField(db_column='MucXuPhatTuyetDoi', max_length=100, blank=True, null=True)
    mo_ta = models.CharField(db_column='MoTa', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'CAU_HINH_VI_PHAM_QUY_CHE'

    def __str__(self):
        return self.ten_vi_pham


class BienBanViPham(models.Model):
    ma_bien_ban = models.CharField(db_column='MaBienBan', max_length=20, primary_key=True)
    du_thi = models.ForeignKey(SinhVienDuThi, models.DO_NOTHING, db_column='MaDuThi', related_name='bien_ban_vi_pham')
    noi_dung = models.CharField(db_column='NoiDung', max_length=255, blank=True, null=True)
    cau_hinh_vi_pham = models.ForeignKey(CauHinhViPhamQuyChe, models.DO_NOTHING, db_column='MaCauHinhViPham', blank=True, null=True)
    tang_vat_vi_pham = models.CharField(db_column='TangVatViPham', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'BIEN_BAN_VI_PHAM'

    def __str__(self):
        return self.ma_bien_ban


class BienBanBanGiao(models.Model):
    ma_bien_ban = models.CharField(db_column='MaBienBan', max_length=20, primary_key=True)
    ca_thi = models.ForeignKey(CaThiHp, models.DO_NOTHING, db_column='MaCaThi', related_name='bien_ban_ban_giao')
    sl_vang_thi = models.IntegerField(db_column='SLVangThi', blank=True, null=True)
    sl_du_thi = models.IntegerField(db_column='SLDuThi', blank=True, null=True)
    diem_cham_khong_cho_thi = models.IntegerField(db_column='DiemChamKhongChoThi', blank=True, null=True)
    khien_trach = models.IntegerField(db_column='KhienTrach', blank=True, null=True)
    canh_cao = models.IntegerField(db_column='CanhCao', blank=True, null=True)
    dinh_chi = models.IntegerField(db_column='DinhChi', blank=True, null=True)
    xu_ly_khac = models.CharField(db_column='XuLyKhac', max_length=255, blank=True, null=True)
    cho_thuoc_tai_cho = models.IntegerField(db_column='ChoThucTaiCho', blank=True, null=True)
    di_benh_vien_van_thi = models.IntegerField(db_column='DiBenhVien_VanThi', blank=True, null=True)
    di_benh_vien_bo_thi = models.IntegerField(db_column='DiBenhVien_BoThi', blank=True, null=True)
    so_luong_bai_thi = models.IntegerField(db_column='SoLuongBaiThi', blank=True, null=True)
    so_luong_to_giay_thi = models.IntegerField(db_column='SoLuongToGiayThi', blank=True, null=True)
    so_luong_bai_thi_that_lac = models.IntegerField(db_column='SoLuongBaiThiThatLac', blank=True, null=True)
    su_co_thi_may = models.CharField(db_column='SuCoThiMay', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'BIEN_BAN_BAN_GIAO'

    def __str__(self):
        return self.ma_bien_ban


class TuiBaiThi(models.Model):
    ma_tui_bai_thi = models.CharField(db_column='MaTuiBaiThi', max_length=20, primary_key=True)
    ca_thi = models.ForeignKey(CaThiHp, models.DO_NOTHING, db_column='MaCaThi')
    so_luong_bai = models.IntegerField(db_column='SoLuongBai', blank=True, null=True)
    trang_thai_tui = models.CharField(db_column='TrangThaiTui', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'TUI_BAI_THI'


class TuiPhach(models.Model):
    ma_tui_phach = models.CharField(db_column='MaTuiPhach', max_length=20, primary_key=True)
    tui_bai_thi = models.ForeignKey(TuiBaiThi, models.DO_NOTHING, db_column='MaTuiBaiThi')
    so_luong_bai = models.IntegerField(db_column='SoLuongBai', blank=True, null=True)
    mat_khau = models.CharField(db_column='MatKhau', max_length=50, blank=True, null=True)
    trang_thai_tui = models.CharField(db_column='TrangThaiTui', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'TUI_PHACH'


class MaPhach(models.Model):
    ma_phach = models.CharField(db_column='MaPhach', max_length=20, primary_key=True)
    tui_phach = models.ForeignKey(TuiPhach, models.DO_NOTHING, db_column='MaTuiPhach')
    du_thi = models.ForeignKey(SinhVienDuThi, models.DO_NOTHING, db_column='MaDuThi')
    so_phach = models.CharField(db_column='SoPhach', max_length=20, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'MA_PHACH'


class NhapDiemCuoiKy(models.Model):
    ma_nhap_diem = models.CharField(db_column='MaNhapDiem', max_length=20, primary_key=True)
    ma_phach = models.ForeignKey(MaPhach, models.DO_NOTHING, db_column='MaPhach', blank=True, null=True)
    nhap_lan_1 = models.FloatField(db_column='NhapLan1', blank=True, null=True)
    nhap_lan_2 = models.FloatField(db_column='NhapLan2', blank=True, null=True)
    diem_cuoi_cung = models.FloatField(db_column='DiemCuoiCung', blank=True, null=True)
    diem_thi = models.ForeignKey(DiemThi, models.DO_NOTHING, db_column='MaDiemThi', blank=True, null=True)

    class Meta:
        db_table = 'NHAP_DIEM_CUOI_KY'
        constraints = [
            models.UniqueConstraint(fields=['diem_thi'], name='uniq_nhap_diem_cuoi_ky_diem_thi'),
            models.UniqueConstraint(fields=['ma_phach'], name='uniq_nhap_diem_cuoi_ky_ma_phach'),
        ]


class PhanCongChamThi(models.Model):
    ma_phan_cong = models.CharField(db_column='MaPhanCong', max_length=20, primary_key=True)
    tui_phach = models.ForeignKey(TuiPhach, models.DO_NOTHING, db_column='MaTuiPhach')
    giang_vien = models.ForeignKey(GiangVien, models.DO_NOTHING, db_column='MaGiangVien')
    loai_cham = models.CharField(db_column='LoaiCham', max_length=50, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'PHAN_CONG_CHAM_THI'


class PhieuGiaoNhan(models.Model):
    ma_phieu = models.CharField(db_column='MaPhieu', max_length=20, primary_key=True)
    giang_vien = models.ForeignKey(GiangVien, models.DO_NOTHING, db_column='MaGiangVien')
    loai_phieu = models.CharField(db_column='LoaiPhieu', max_length=50, blank=True, null=True)
    nguoi_giao = models.CharField(db_column='NguoiGiao', max_length=100, blank=True, null=True)
    don_vi_giao = models.CharField(db_column='DonViGiao', max_length=100, blank=True, null=True)
    nguoi_nhan = models.CharField(db_column='NguoiNhan', max_length=100, blank=True, null=True)
    don_vi_nhan = models.CharField(db_column='DonViNhan', max_length=100, blank=True, null=True)
    ngay_giao = models.DateField(db_column='NgayGiao', blank=True, null=True)
    ngay_xac_nhan = models.DateField(db_column='NgayXacNhan', blank=True, null=True)
    bien_ban_giao_nhan = models.CharField(db_column='BienBanGiaoNhan', max_length=255, blank=True, null=True)
    ly_do_tu_choi = models.CharField(db_column='LyDoTuChoi', max_length=255, blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'PHIEU_GIAO_NHAN'


class ChiTietGiaoNhan(models.Model):
    pk = models.CompositePrimaryKey('phieu', 'tui_phach')
    phieu = models.ForeignKey(PhieuGiaoNhan, models.DO_NOTHING, db_column='MaPhieu')
    tui_phach = models.ForeignKey(TuiPhach, models.DO_NOTHING, db_column='MaTuiPhach')
    tinh_trang_tui = models.CharField(db_column='TinhTrangTui', max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'CHI_TIET_GIAO_NHAN'
