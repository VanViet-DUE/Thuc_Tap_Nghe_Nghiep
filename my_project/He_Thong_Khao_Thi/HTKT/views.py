from datetime import datetime
from io import BytesIO
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile
from xml.sax.saxutils import escape

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import (
    BienBanBanGiao,
    BienBanViPham,
    CaThiHp,
    CauHinhCotDiemC,
    CauHinhCotDiemT,
    CauHinhViPhamQuyChe,
    DangKyLopHp,
    DiemThanhPhan,
    DiemThi,
    GiangVien,
    HanNhapDiemTp,
    HocKy,
    HocPhan,
    LopHocPhan,
    MaPhach,
    NhapDiemCuoiKy,
    PhanCongChamThi,
    PhienBanCotDiem,
    PhanCongCoiThi,
    SinhVienDuThi,
    ThayDoiCoiThi,
    TuiPhach,
)

THU_KY_COI_THI_GROUPS = ('Thukycoithi', 'ThuKyCoiThi')
KHAO_THI_GROUPS = ('KhaoThi',)
CHUYEN_VIEN_HE_THONG_GROUPS = ('Chuyenvienhethong', 'ChuyenVienHeThong')
GIANG_VIEN_GROUPS = ('Giangvien', 'GiangVien')


def _in_any_group(user, group_names):
    return user.is_authenticated and user.groups.filter(name__in=group_names).exists()


def _is_thu_ky_coi_thi(user):
    return _in_any_group(user, THU_KY_COI_THI_GROUPS)


def _is_khao_thi(user):
    return _in_any_group(user, KHAO_THI_GROUPS)


def _is_chuyen_vien_he_thong(user):
    return _in_any_group(user, CHUYEN_VIEN_HE_THONG_GROUPS)


def _is_giang_vien(user):
    return _in_any_group(user, GIANG_VIEN_GROUPS)


def _base_context(request, **context):
    context['is_thu_ky_coi_thi'] = _is_thu_ky_coi_thi(request.user)
    context['is_khao_thi'] = _is_khao_thi(request.user)
    context['is_chuyen_vien_he_thong'] = _is_chuyen_vien_he_thong(request.user)
    context['is_giang_vien'] = _is_giang_vien(request.user)
    return context


def thu_ky_coi_thi_required(view_func):
    @login_required(login_url='login')
    def wrapped(request, *args, **kwargs):
        if not _is_thu_ky_coi_thi(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def khao_thi_required(view_func):
    @login_required(login_url='login')
    def wrapped(request, *args, **kwargs):
        if not _is_khao_thi(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def chuyen_vien_he_thong_required(view_func):
    @login_required(login_url='login')
    def wrapped(request, *args, **kwargs):
        if not _is_chuyen_vien_he_thong(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def giang_vien_required(view_func):
    @login_required(login_url='login')
    def wrapped(request, *args, **kwargs):
        if not _is_giang_vien(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def giang_vien_or_khao_thi_required(view_func):
    @login_required(login_url='login')
    def wrapped(request, *args, **kwargs):
        if not (_is_giang_vien(request.user) or _is_khao_thi(request.user)):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def _next_violation_report_id():
    existing_ids = BienBanViPham.objects.filter(ma_bien_ban__startswith='BBVP').values_list('ma_bien_ban', flat=True)
    next_number = 1
    for existing_id in existing_ids:
        digits = ''.join(ch for ch in existing_id if ch.isdigit())
        if digits:
            next_number = max(next_number, int(digits) + 1)
    return f'BBVP{next_number:06d}'


def _post_int(request, field_name):
    value = request.POST.get(field_name, '').strip()
    if value in ('', '-'):
        return None
    try:
        return int(value)
    except ValueError:
        return None


def login_view(request):
    if request.user.is_authenticated:
        if _is_thu_ky_coi_thi(request.user):
            return redirect('exam_session_list')
        if _is_khao_thi(request.user):
            return redirect('absent_student_list')
        if _is_chuyen_vien_he_thong(request.user):
            return redirect('component_score_time_config')
        if _is_giang_vien(request.user):
            return redirect('component_score_entry')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is None:
            return render(request, 'HTKT/login.html', {
                'error': 'Tài khoản hoặc mật khẩu không đúng.',
                'username': username,
            })

        if not (_is_thu_ky_coi_thi(user) or _is_khao_thi(user) or _is_chuyen_vien_he_thong(user) or _is_giang_vien(user)):
            return render(request, 'HTKT/login.html', {
                'error': 'Tài khoản không thuộc nhóm được phép sử dụng hệ thống.',
                'username': username,
            })

        login(request, user)
        if _is_chuyen_vien_he_thong(user):
            return redirect('component_score_time_config')
        if _is_giang_vien(user):
            return redirect('component_score_entry')
        if _is_khao_thi(user):
            return redirect('absent_student_list')
        return redirect('exam_session_list')

    return render(request, 'HTKT/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


def _parse_date(value):
    if not value:
        return None
    for fmt in ('%Y-%m-%d', '%d/%m/%Y'):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def _parse_score(value):
    value = str(value).strip().replace(',', '.')
    if value == '':
        return None
    try:
        score = float(value)
    except ValueError:
        return None
    if score < 0 or score > 10:
        return None
    return score


def _component_score_window_open(lop_hp):
    now = timezone.localtime()
    config = (
        HanNhapDiemTp.objects
        .filter(hoc_ky=lop_hp.hoc_ky)
        .order_by('-thoi_gian_bat_dau', '-ma_han_diem_tp')
        .first()
    )
    if not config:
        return True
    if config.trang_thai == 'Mở thủ công':
        return True
    if not config.thoi_gian_bat_dau or not config.thoi_gian_ket_thuc:
        return False
    return config.thoi_gian_bat_dau <= now <= config.thoi_gian_ket_thuc


def _exam_status(ca_thi, now):
    start_at = timezone.make_aware(datetime.combine(ca_thi.lich_thi.ngay_thi, ca_thi.gio_bat_dau))
    end_at = timezone.make_aware(datetime.combine(ca_thi.lich_thi.ngay_thi, ca_thi.gio_ket_thuc))

    if now < start_at:
        return 'Chưa bắt đầu', 'status-upcoming'
    if start_at <= now <= end_at:
        return 'Đang diễn ra', 'status-progress'
    return 'Đã kết thúc', 'status-done'


@thu_ky_coi_thi_required
def exam_session_list(request):
    selected_hoc_ky = request.GET.get('hoc_ky', '')
    selected_hoc_phan = request.GET.get('hoc_phan', '')
    selected_ngay_thi = request.GET.get('ngay_thi', '')
    selected_khu_toa = request.GET.get('khu_toa', '')
    selected_gio_bat_dau = request.GET.get('gio_bat_dau', '')
    keyword = request.GET.get('q', '').strip()

    ca_thi_qs = (
        CaThiHp.objects
        .select_related('lich_thi__hoc_phan', 'lich_thi__ky_thi__hoc_ky', 'phong')
        .annotate(
            so_can_bo=Count('phan_cong_coi_thi', distinct=True),
            so_can_bo_da_diem_danh=Count(
                'phan_cong_coi_thi',
                filter=Q(phan_cong_coi_thi__diem_danh__iexact='Đã điểm danh'),
                distinct=True,
            ),
        )
    )

    if selected_hoc_ky:
        ca_thi_qs = ca_thi_qs.filter(lich_thi__ky_thi__hoc_ky_id=selected_hoc_ky)
    if selected_hoc_phan:
        ca_thi_qs = ca_thi_qs.filter(lich_thi__hoc_phan_id=selected_hoc_phan)

    ngay_thi = _parse_date(selected_ngay_thi)
    if ngay_thi:
        ca_thi_qs = ca_thi_qs.filter(lich_thi__ngay_thi=ngay_thi)

    if selected_khu_toa:
        ca_thi_qs = ca_thi_qs.filter(phong__vi_tri__icontains=selected_khu_toa)
    if selected_gio_bat_dau:
        ca_thi_qs = ca_thi_qs.filter(gio_bat_dau=selected_gio_bat_dau)
    if keyword:
        ca_thi_qs = ca_thi_qs.filter(
            Q(ma_ca_thi__icontains=keyword)
            | Q(phong__ma_phong__icontains=keyword)
            | Q(phong__ten_phong__icontains=keyword)
            | Q(lich_thi__hoc_phan__ma_hoc_phan__icontains=keyword)
            | Q(lich_thi__hoc_phan__ten_hoc_phan__icontains=keyword)
        )

    now = timezone.localtime()
    rows = []
    for index, ca_thi in enumerate(ca_thi_qs, start=1):
        status_text, status_class = _exam_status(ca_thi, now)
        ca_thi.so_can_bo = ca_thi.phan_cong_coi_thi.count()
        ca_thi.so_can_bo_da_diem_danh = ca_thi.phan_cong_coi_thi.filter(diem_danh__in=['Đã điểm danh', 'ÄÃ£ Ä‘iá»ƒm danh']).count()
        if ca_thi.so_can_bo == 0:
            attendance_text = 'Chưa phân công'
            attendance_class = 'status-muted'
        elif ca_thi.so_can_bo == ca_thi.so_can_bo_da_diem_danh:
            attendance_text = 'Đã điểm danh'
            attendance_class = 'link-blue'
        else:
            attendance_text = f'{ca_thi.so_can_bo_da_diem_danh}/{ca_thi.so_can_bo} đã điểm danh'
            attendance_class = 'status-progress'

        rows.append({
            'stt': index,
            'ma_ca_thi': ca_thi.ma_ca_thi,
            'hoc_phan': ca_thi.lich_thi.hoc_phan,
            'ngay_thi': ca_thi.lich_thi.ngay_thi,
            'gio_bat_dau': ca_thi.gio_bat_dau,
            'gio_ket_thuc': ca_thi.gio_ket_thuc,
            'phong_thi': ca_thi.phong,
            'attendance_text': attendance_text,
            'attendance_class': attendance_class,
            'status_text': status_text,
            'status_class': status_class,
            'detail_url': f'/ca-thi/{ca_thi.ma_ca_thi}/',
        })

    hoc_ky_options = HocKy.objects.order_by('-nam_hoc', 'ten_hoc_ky')
    hoc_phan_options = HocPhan.objects.order_by('ma_hoc_phan')
    khu_toa_options = (
        CaThiHp.objects
        .select_related('phong')
        .exclude(phong__vi_tri__isnull=True)
        .exclude(phong__vi_tri='')
        .values_list('phong__vi_tri', flat=True)
        .distinct()
        .order_by('phong__vi_tri')
    )
    gio_bat_dau_options = (
        CaThiHp.objects
        .values_list('gio_bat_dau', flat=True)
        .distinct()
        .order_by('gio_bat_dau')
    )

    return render(request, 'HTKT/exam_session_list.html', _base_context(request,
        rows=rows,
        hoc_ky_options=hoc_ky_options,
        hoc_phan_options=hoc_phan_options,
        khu_toa_options=khu_toa_options,
        gio_bat_dau_options=gio_bat_dau_options,
        filters={
            'hoc_ky': selected_hoc_ky,
            'hoc_phan': selected_hoc_phan,
            'ngay_thi': selected_ngay_thi,
            'khu_toa': selected_khu_toa,
            'gio_bat_dau': selected_gio_bat_dau,
            'q': keyword,
        },
        active_nav='exam_sessions',
    ))


@thu_ky_coi_thi_required
def exam_staff_attendance(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        phan_cong = get_object_or_404(PhanCongCoiThi, ma_phan_cong=request.POST.get('phan_cong', ''))
        if action == 'attendance':
            phan_cong.diem_danh = 'Đã điểm danh' if request.POST.get('checked') == '1' else 'Chưa điểm danh'
            phan_cong.save(update_fields=['diem_danh'])
        elif action == 'change_staff':
            new_staff = get_object_or_404(GiangVien, ma_giang_vien=request.POST.get('new_staff_code', '').strip())
            ThayDoiCoiThi.objects.create(
                ma_thay_doi=_next_staff_change_id(),
                phan_cong=phan_cong,
                giang_vien=new_staff,
                ly_do=request.POST.get('reason', '').strip() or 'Thay đổi cán bộ coi thi',
            )
            phan_cong.giang_vien = new_staff
            phan_cong.diem_danh = 'Chưa điểm danh'
            phan_cong.save(update_fields=['giang_vien', 'diem_danh'])
        return redirect(request.POST.get('next') or '/diem-danh-can-bo-coi-thi/?saved=1')

    selected_hoc_ky = request.GET.get('hoc_ky', '')
    selected_hoc_phan = request.GET.get('hoc_phan', '')
    selected_ngay_thi = request.GET.get('ngay_thi', '')
    selected_khu_toa = request.GET.get('khu_toa', '')
    selected_gio_bat_dau = request.GET.get('gio_bat_dau', '')
    keyword = request.GET.get('q', '').strip()

    assignment_qs = (
        PhanCongCoiThi.objects
        .select_related('giang_vien', 'ca_thi__lich_thi__hoc_phan', 'ca_thi__lich_thi__ky_thi__hoc_ky', 'ca_thi__phong')
        .order_by('ca_thi__lich_thi__ngay_thi', 'ca_thi__gio_bat_dau', 'ca_thi__phong_id', 'ma_phan_cong')
    )
    if selected_hoc_ky:
        assignment_qs = assignment_qs.filter(ca_thi__lich_thi__ky_thi__hoc_ky_id=selected_hoc_ky)
    if selected_hoc_phan:
        assignment_qs = assignment_qs.filter(ca_thi__lich_thi__hoc_phan_id=selected_hoc_phan)
    ngay_thi = _parse_date(selected_ngay_thi)
    if ngay_thi:
        assignment_qs = assignment_qs.filter(ca_thi__lich_thi__ngay_thi=ngay_thi)
    if selected_khu_toa:
        assignment_qs = assignment_qs.filter(ca_thi__phong__vi_tri__icontains=selected_khu_toa)
    if selected_gio_bat_dau:
        assignment_qs = assignment_qs.filter(ca_thi__gio_bat_dau=selected_gio_bat_dau)
    if keyword:
        assignment_qs = assignment_qs.filter(
            Q(ma_phan_cong__icontains=keyword)
            | Q(giang_vien__ma_giang_vien__icontains=keyword)
            | Q(giang_vien__ho_ten__icontains=keyword)
            | Q(ca_thi__ma_ca_thi__icontains=keyword)
            | Q(ca_thi__phong__ma_phong__icontains=keyword)
        )

    rows = []
    for index, assignment in enumerate(assignment_qs, start=1):
        ca_thi = assignment.ca_thi
        rows.append({
            'stt': index,
            'ma': assignment.ma_phan_cong,
            'ten_hoc_phan': f'{ca_thi.lich_thi.hoc_phan.ma_hoc_phan} - {ca_thi.lich_thi.hoc_phan.ten_hoc_phan}',
            'ngay_thi': ca_thi.lich_thi.ngay_thi,
            'gio_bat_dau': ca_thi.gio_bat_dau,
            'ten_can_bo': assignment.giang_vien.ho_ten,
            'ma_can_bo': assignment.giang_vien.ma_giang_vien,
            'nhiem_vu': assignment.vai_tro or '-',
            'phong_thi': ca_thi.phong.ten_phong,
            'is_attended': assignment.diem_danh in ['Đã điểm danh', 'ÄÃ£ Ä‘iá»ƒm danh'],
        })

    return render(request, 'HTKT/exam_staff_attendance.html', _base_context(
        request,
        rows=rows,
        staff_options=GiangVien.objects.order_by('ma_giang_vien'),
        hoc_ky_options=HocKy.objects.order_by('-nam_hoc', 'ten_hoc_ky'),
        hoc_phan_options=HocPhan.objects.order_by('ma_hoc_phan'),
        khu_toa_options=(
            CaThiHp.objects.exclude(phong__vi_tri__isnull=True).exclude(phong__vi_tri='')
            .values_list('phong__vi_tri', flat=True).distinct().order_by('phong__vi_tri')
        ),
        gio_bat_dau_options=CaThiHp.objects.values_list('gio_bat_dau', flat=True).distinct().order_by('gio_bat_dau'),
        filters={
            'hoc_ky': selected_hoc_ky,
            'hoc_phan': selected_hoc_phan,
            'ngay_thi': selected_ngay_thi,
            'khu_toa': selected_khu_toa,
            'gio_bat_dau': selected_gio_bat_dau,
            'q': keyword,
        },
        saved=request.GET.get('saved', ''),
        active_nav='staff_attendance',
    ))


@thu_ky_coi_thi_required
def exam_session_detail(request, ma_ca_thi):
    ca_thi = get_object_or_404(
        CaThiHp.objects.select_related(
            'lich_thi__hoc_phan',
            'lich_thi__ky_thi__hoc_ky',
            'phong',
        ),
        ma_ca_thi=ma_ca_thi,
    )
    if request.method == 'POST':
        bien_ban_ban_giao, _ = BienBanBanGiao.objects.get_or_create(
            ca_thi=ca_thi,
            defaults={'ma_bien_ban': f'BBBG_{ca_thi.ma_ca_thi}'.replace('CT_', '')[:20]},
        )
        bien_ban_ban_giao.sl_du_thi = _post_int(request, 'sl_du_thi')
        bien_ban_ban_giao.sl_vang_thi = _post_int(request, 'sl_vang_thi')
        bien_ban_ban_giao.diem_cham_khong_cho_thi = _post_int(request, 'diem_cham_khong_cho_thi')
        bien_ban_ban_giao.khien_trach = _post_int(request, 'khien_trach')
        bien_ban_ban_giao.canh_cao = _post_int(request, 'canh_cao')
        bien_ban_ban_giao.dinh_chi = _post_int(request, 'dinh_chi')
        bien_ban_ban_giao.xu_ly_khac = request.POST.get('xu_ly_khac', '').strip()
        bien_ban_ban_giao.cho_thuoc_tai_cho = _post_int(request, 'cho_thuoc_tai_cho')
        bien_ban_ban_giao.di_benh_vien_van_thi = _post_int(request, 'di_benh_vien_van_thi')
        bien_ban_ban_giao.di_benh_vien_bo_thi = _post_int(request, 'di_benh_vien_bo_thi')
        bien_ban_ban_giao.so_luong_bai_thi = _post_int(request, 'so_luong_bai_thi')
        bien_ban_ban_giao.so_luong_to_giay_thi = _post_int(request, 'so_luong_to_giay_thi')
        bien_ban_ban_giao.so_luong_bai_thi_that_lac = _post_int(request, 'so_luong_bai_thi_that_lac')
        bien_ban_ban_giao.su_co_thi_may = request.POST.get('su_co_thi_may', '').strip()
        bien_ban_ban_giao.save()

        absent_codes = request.POST.getlist('absent_student_code')
        absent_notes = request.POST.getlist('absent_note')
        absent_note_by_code = dict(zip(absent_codes, absent_notes))
        du_thi_rows = SinhVienDuThi.objects.filter(ca_thi=ca_thi).select_related('dang_ky__sinh_vien')
        for du_thi in du_thi_rows:
            student_code = du_thi.dang_ky.sinh_vien.ma_sinh_vien
            if student_code in absent_note_by_code:
                du_thi.diem_danh = 'Vắng thi'
                du_thi.trang_thai = 'Vắng thi'
                du_thi.ly_do_vang_thi = absent_note_by_code.get(student_code, '').strip() or None
            elif du_thi.diem_danh == 'Vắng thi':
                du_thi.diem_danh = 'Đã dự thi'
                du_thi.trang_thai = 'Đã dự thi'
                du_thi.ly_do_vang_thi = None
            du_thi.save(update_fields=['diem_danh', 'trang_thai', 'ly_do_vang_thi'])

        BienBanViPham.objects.filter(du_thi__ca_thi=ca_thi).delete()
        violation_codes = request.POST.getlist('violation_student_code')
        violation_contents = request.POST.getlist('violation_content')
        violation_evidences = request.POST.getlist('violation_evidence')
        violation_penalties = request.POST.getlist('violation_penalty')
        for index, student_code in enumerate(violation_codes):
            du_thi = du_thi_rows.filter(dang_ky__sinh_vien__ma_sinh_vien=student_code).first()
            if not du_thi:
                continue
            penalty_id = violation_penalties[index] if index < len(violation_penalties) else ''
            penalty_config = CauHinhViPhamQuyChe.objects.filter(ma_cau_hinh_vi_pham=penalty_id).first()
            BienBanViPham.objects.create(
                ma_bien_ban=_next_violation_report_id(),
                du_thi=du_thi,
                noi_dung=violation_contents[index].strip() if index < len(violation_contents) else '',
                cau_hinh_vi_pham=penalty_config,
                tang_vat_vi_pham=violation_evidences[index].strip() if index < len(violation_evidences) else '',
            )

        return redirect(f'/ca-thi/{ca_thi.ma_ca_thi}/?saved=1')

    phan_cong = list(
        ca_thi.phan_cong_coi_thi
        .select_related('giang_vien')
        .order_by('vai_tro', 'ma_phan_cong')
    )
    giang_thi_1 = phan_cong[0].giang_vien.ho_ten if len(phan_cong) > 0 else '-'
    giang_thi_2 = phan_cong[1].giang_vien.ho_ten if len(phan_cong) > 1 else '-'

    du_thi_qs = (
        SinhVienDuThi.objects
        .filter(ca_thi=ca_thi)
        .select_related('dang_ky__sinh_vien__lop')
    )
    vang_thi_qs = du_thi_qs.filter(Q(diem_danh__icontains='Vắng') | Q(trang_thai__icontains='Vắng'))
    vi_pham_qs = (
        BienBanViPham.objects
        .filter(du_thi__ca_thi=ca_thi)
        .select_related('du_thi__dang_ky__sinh_vien__lop', 'cau_hinh_vi_pham')
        .order_by('ma_bien_ban')
    )
    bien_ban_ban_giao = BienBanBanGiao.objects.filter(ca_thi=ca_thi).first()
    status_text, status_class = _exam_status(ca_thi, timezone.localtime())

    absent_rows = []
    for index, du_thi in enumerate(vang_thi_qs, start=1):
        sinh_vien = du_thi.dang_ky.sinh_vien
        absent_rows.append({
            'stt': index,
            'ma_sinh_vien': sinh_vien.ma_sinh_vien,
            'ho_ten': sinh_vien.ho_ten,
            'lop': sinh_vien.lop.ten_lop if sinh_vien.lop else '-',
            'ghi_chu': du_thi.ly_do_vang_thi or '-',
        })

    student_options = []
    for du_thi in du_thi_qs.order_by('dang_ky__sinh_vien__ma_sinh_vien'):
        sinh_vien = du_thi.dang_ky.sinh_vien
        student_options.append({
            'ma_du_thi': du_thi.ma_du_thi,
            'ma_sinh_vien': sinh_vien.ma_sinh_vien,
            'ho_ten': sinh_vien.ho_ten,
            'lop': sinh_vien.lop.ten_lop if sinh_vien.lop else '-',
        })

    violation_options = CauHinhViPhamQuyChe.objects.order_by('ten_vi_pham')

    violation_rows = []
    for index, bien_ban in enumerate(vi_pham_qs, start=1):
        sinh_vien = bien_ban.du_thi.dang_ky.sinh_vien
        cau_hinh = bien_ban.cau_hinh_vi_pham
        violation_rows.append({
            'stt': index,
            'ma_sinh_vien': sinh_vien.ma_sinh_vien,
            'ho_ten': sinh_vien.ho_ten,
            'lop': sinh_vien.lop.ten_lop if sinh_vien.lop else '-',
            'noi_dung': bien_ban.noi_dung or '-',
            'tang_vat': bien_ban.tang_vat_vi_pham or '-',
            'muc_xu_phat': (cau_hinh.muc_xu_phat_tuyet_doi or cau_hinh.muc_xu_phat_tuong_doi) if cau_hinh else '-',
            'ma_cau_hinh_vi_pham': cau_hinh.ma_cau_hinh_vi_pham if cau_hinh else '',
        })

    total_students = du_thi_qs.count() or ca_thi.lich_thi.so_luong_sv or 0
    absent_count = vang_thi_qs.count()
    violation_count = vi_pham_qs.count()
    attended_count = total_students - absent_count if total_students else 0
    collected_exam_count = (
        bien_ban_ban_giao.so_luong_bai_thi
        if bien_ban_ban_giao and bien_ban_ban_giao.so_luong_bai_thi is not None
        else '-'
    )

    return render(request, 'HTKT/exam_session_detail.html', _base_context(request,
        ca_thi=ca_thi,
        hoc_phan=ca_thi.lich_thi.hoc_phan,
        hoc_ky=ca_thi.lich_thi.ky_thi.hoc_ky,
        ky_thi=ca_thi.lich_thi.ky_thi,
        status_text=status_text,
        status_class=status_class,
        giang_thi_1=giang_thi_1,
        giang_thi_2=giang_thi_2,
        total_students=total_students or '-',
        absent_count=absent_count or '-',
        attended_count=attended_count or '-',
        violation_count=violation_count or '-',
        collected_exam_count=collected_exam_count,
        bien_ban=bien_ban_ban_giao,
        absent_rows=absent_rows,
        student_options=student_options,
        violation_options=violation_options,
        violation_rows=violation_rows,
        active_nav='exam_sessions',
    ))


@khao_thi_required
def absent_student_list(request):
    selected_hoc_ky = request.GET.get('hoc_ky', '')
    selected_ngay_thi = request.GET.get('ngay_thi', '')
    selected_trang_thai = request.GET.get('trang_thai', '')
    error_du_thi = request.GET.get('error_du_thi', '')
    success_du_thi = request.GET.get('success_du_thi', '')

    vang_thi_qs = (
        SinhVienDuThi.objects
        .filter(diem_danh='Vắng thi')
        .select_related(
            'dang_ky__sinh_vien__lop',
            'dang_ky__lop_hp__hoc_phan',
            'ca_thi__lich_thi__hoc_phan',
            'ca_thi__lich_thi__ky_thi__hoc_ky',
        )
        .order_by('ca_thi__lich_thi__ngay_thi', 'dang_ky__sinh_vien__ma_sinh_vien')
    )

    if selected_hoc_ky:
        vang_thi_qs = vang_thi_qs.filter(ca_thi__lich_thi__ky_thi__hoc_ky_id=selected_hoc_ky)

    ngay_thi = _parse_date(selected_ngay_thi)
    if ngay_thi:
        vang_thi_qs = vang_thi_qs.filter(ca_thi__lich_thi__ngay_thi=ngay_thi)

    if selected_trang_thai:
        vang_thi_qs = vang_thi_qs.filter(trang_thai=selected_trang_thai)

    rows = []
    now = timezone.localtime()
    for index, du_thi in enumerate(vang_thi_qs, start=1):
        sinh_vien = du_thi.dang_ky.sinh_vien
        hoc_phan = du_thi.ca_thi.lich_thi.hoc_phan
        current_schedules = []
        student_exam_rows = (
            SinhVienDuThi.objects
            .filter(dang_ky__sinh_vien=sinh_vien)
            .select_related('ca_thi__lich_thi__hoc_phan', 'ca_thi__phong')
            .order_by('ca_thi__lich_thi__ngay_thi', 'ca_thi__gio_bat_dau')
        )
        for schedule_index, student_exam in enumerate(student_exam_rows, start=1):
            schedule_exam = student_exam.ca_thi
            schedule_course = schedule_exam.lich_thi.hoc_phan
            current_schedules.append({
                'stt': schedule_index,
                'hoc_phan': schedule_course.ten_hoc_phan,
                'ngay_thi': schedule_exam.lich_thi.ngay_thi,
                'gio_thi': f'{schedule_exam.gio_bat_dau:%H:%M}-{schedule_exam.gio_ket_thuc:%H:%M}',
                'danh_sach_lop_thi': schedule_exam.phong.ten_phong,
            })

        available_sessions = []
        available_session_rows = (
            CaThiHp.objects
            .filter(lich_thi__hoc_phan=hoc_phan)
            .exclude(ma_ca_thi=du_thi.ca_thi_id)
            .select_related('lich_thi__hoc_phan', 'phong')
            .order_by('lich_thi__ngay_thi', 'gio_bat_dau')
        )
        for available_index, ca_thi in enumerate(available_session_rows, start=1):
            start_at = timezone.make_aware(datetime.combine(ca_thi.lich_thi.ngay_thi, ca_thi.gio_bat_dau))
            if start_at <= now:
                continue
            available_sessions.append({
                'stt': available_index,
                'ma_ca_thi': ca_thi.ma_ca_thi,
                'ten_hoc_phan': ca_thi.lich_thi.hoc_phan.ten_hoc_phan,
                'ngay_thi': ca_thi.lich_thi.ngay_thi,
                'gio_thi': f'{ca_thi.gio_bat_dau:%H:%M}-{ca_thi.gio_ket_thuc:%H:%M}',
                'danh_sach_lop_thi': ca_thi.phong.ten_phong,
            })

        trang_thai = du_thi.trang_thai or 'Chờ xử lý'
        selected_tinh_trang = ''
        if du_thi.trang_thai in ('Đã chuyển kỳ thi', 'Đã chuyển ca thi') or du_thi.diem_danh == 'Có Phép':
            selected_tinh_trang = 'co_phep'
        elif du_thi.trang_thai == 'Đã xử lý' or du_thi.diem_danh == 'Không Phép':
            selected_tinh_trang = 'khong_phep'
        if selected_tinh_trang == 'co_phep':
            diem_danh = 'Có phép'
        elif selected_tinh_trang == 'khong_phep':
            diem_danh = 'Không phép'
        else:
            diem_danh = du_thi.diem_danh or '-'
        if 'Chờ' in trang_thai:
            trang_thai_class = 'status-pending'
        elif 'chuyển' in trang_thai.lower():
            trang_thai_class = 'status-transferred'
        else:
            trang_thai_class = 'status-handled'
        rows.append({
            'stt': index,
            'detail_url': f'/sinh-vien-vang-thi/{du_thi.ma_du_thi}/',
            'transfer_url': f'/sinh-vien-vang-thi/{du_thi.ma_du_thi}/chuyen-ca/',
            'modal_id': f'absent-modal-{du_thi.ma_du_thi}',
            'transfer_modal_id': f'transfer-modal-{du_thi.ma_du_thi}',
            'ma_du_thi': du_thi.ma_du_thi,
            'ma_sinh_vien': sinh_vien.ma_sinh_vien,
            'ho_ten': sinh_vien.ho_ten,
            'lop': sinh_vien.lop.ten_lop if sinh_vien.lop else '-',
            'hoc_phan': f'{hoc_phan.ma_hoc_phan} - {hoc_phan.ten_hoc_phan}',
            'ngay_thi': du_thi.ca_thi.lich_thi.ngay_thi,
            'ly_do': du_thi.ly_do_vang_thi or '-',
            'diem_danh': diem_danh,
            'trang_thai': trang_thai,
            'selected_tinh_trang': selected_tinh_trang,
            'show_error': error_du_thi == du_thi.ma_du_thi,
            'show_success': success_du_thi == du_thi.ma_du_thi,
            'current_schedules': current_schedules,
            'available_sessions': available_sessions,
            'diem_danh_class': 'status-pending' if not selected_tinh_trang else ('status-denied' if selected_tinh_trang == 'khong_phep' else 'status-allowed'),
            'trang_thai_class': trang_thai_class,
        })

    hoc_ky_options = HocKy.objects.order_by('-nam_hoc', 'ten_hoc_ky')
    trang_thai_options = (
        SinhVienDuThi.objects
        .exclude(trang_thai__isnull=True)
        .exclude(trang_thai='')
        .values_list('trang_thai', flat=True)
        .distinct()
        .order_by('trang_thai')
    )

    return render(request, 'HTKT/absent_student_list.html', _base_context(request,
        rows=rows,
        hoc_ky_options=hoc_ky_options,
        trang_thai_options=trang_thai_options,
        filters={
            'hoc_ky': selected_hoc_ky,
            'ngay_thi': selected_ngay_thi,
            'trang_thai': selected_trang_thai,
        },
        error_du_thi=error_du_thi,
        success_du_thi=success_du_thi,
        active_nav='absent_students',
    ))


@khao_thi_required
def absent_student_transfer(request, ma_du_thi):
    du_thi = get_object_or_404(
        SinhVienDuThi.objects.select_related('ca_thi__lich_thi__hoc_phan'),
        ma_du_thi=ma_du_thi,
    )
    if request.method == 'POST':
        ma_ca_thi = request.POST.get('ma_ca_thi', '')
        if ma_ca_thi:
            ca_thi_moi = get_object_or_404(
                CaThiHp,
                ma_ca_thi=ma_ca_thi,
                lich_thi__hoc_phan=du_thi.ca_thi.lich_thi.hoc_phan,
            )
            du_thi.ca_thi = ca_thi_moi
            du_thi.diem_danh = 'Vắng thi'
            du_thi.trang_thai = 'Đã chuyển ca thi'
            du_thi.save(update_fields=['ca_thi', 'diem_danh', 'trang_thai'])
            return redirect(f'/sinh-vien-vang-thi/?success_du_thi={du_thi.ma_du_thi}')

    return redirect(f'/sinh-vien-vang-thi/?error_du_thi={du_thi.ma_du_thi}')


@khao_thi_required
def absent_student_detail(request, ma_du_thi):
    du_thi = get_object_or_404(
        SinhVienDuThi.objects.select_related(
            'dang_ky__sinh_vien__lop',
            'ca_thi__lich_thi__hoc_phan',
        ),
        ma_du_thi=ma_du_thi,
    )
    sinh_vien = du_thi.dang_ky.sinh_vien
    hoc_phan = du_thi.ca_thi.lich_thi.hoc_phan
    show_error = False
    selected_tinh_trang = ''

    if request.method == 'POST':
        selected_tinh_trang = request.POST.get('tinh_trang_vang', '')
        ly_do = request.POST.get('ly_do_vang_thi', '').strip()
        is_chuyen_ca = request.POST.get('da_chuyen_ca') == '1'

        if not selected_tinh_trang:
            return redirect(f'/sinh-vien-vang-thi/?error_du_thi={du_thi.ma_du_thi}')
        else:
            du_thi.ly_do_vang_thi = ly_do
            du_thi.diem_danh = 'Vắng thi'
            if selected_tinh_trang == 'co_phep':
                du_thi.trang_thai = 'Đã chuyển ca thi' if is_chuyen_ca else 'Đã chuyển kỳ thi'
            else:
                du_thi.trang_thai = 'Đã xử lý'
            du_thi.save(update_fields=['ly_do_vang_thi', 'diem_danh', 'trang_thai'])
            return redirect('absent_student_list')

    if not selected_tinh_trang:
        if du_thi.trang_thai in ('Đã chuyển kỳ thi', 'Đã chuyển ca thi') or du_thi.diem_danh == 'Có Phép':
            selected_tinh_trang = 'co_phep'
        elif du_thi.trang_thai == 'Đã xử lý' or du_thi.diem_danh == 'Không Phép':
            selected_tinh_trang = 'khong_phep'

    return render(request, 'HTKT/absent_student_detail.html', _base_context(request,
        du_thi=du_thi,
        sinh_vien=sinh_vien,
        hoc_phan=hoc_phan,
        selected_tinh_trang=selected_tinh_trang,
        show_error=show_error,
        active_nav='absent_students',
    ))


def _parse_datetime_local(value):
    if not value:
        return None
    for fmt in ('%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M', '%d/%m/%Y %H:%M'):
        try:
            parsed = datetime.strptime(value, fmt)
            return timezone.make_aware(parsed) if timezone.is_naive(parsed) else parsed
        except ValueError:
            continue
    return None


def _next_score_config_id():
    prefix = 'HNTP'
    last_id = (
        HanNhapDiemTp.objects
        .filter(ma_han_diem_tp__startswith=prefix)
        .order_by('-ma_han_diem_tp')
        .values_list('ma_han_diem_tp', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = HanNhapDiemTp.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_grade_column_config_id():
    prefix = 'PB'
    last_id = (
        PhienBanCotDiem.objects
        .filter(ma_phien_ban__startswith=prefix)
        .order_by('-ma_phien_ban')
        .values_list('ma_phien_ban', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = PhienBanCotDiem.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_grade_column_id():
    prefix = 'CD'
    last_id = (
        CauHinhCotDiemT.objects
        .filter(ma_cot_diem_tp__startswith=prefix)
        .order_by('-ma_cot_diem_tp')
        .values_list('ma_cot_diem_tp', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = CauHinhCotDiemT.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_final_grade_column_id():
    prefix = 'CK'
    last_id = (
        CauHinhCotDiemC.objects
        .filter(ma_cot_diem_ck__startswith=prefix)
        .order_by('-ma_cot_diem_ck')
        .values_list('ma_cot_diem_ck', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = CauHinhCotDiemC.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_violation_penalty_id():
    prefix = 'VP'
    last_id = (
        CauHinhViPhamQuyChe.objects
        .filter(ma_cau_hinh_vi_pham__startswith=prefix)
        .order_by('-ma_cau_hinh_vi_pham')
        .values_list('ma_cau_hinh_vi_pham', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = CauHinhViPhamQuyChe.objects.count() + 1
    return f'{prefix}{number:03d}'


def _validate_penalty_row(name, relative, absolute, description):
    name = name.strip()
    relative = relative.strip()
    absolute = absolute.strip()
    description = description.strip()
    if not name and not relative and not absolute and not description:
        return None, ''

    has_relative = relative != ''
    has_absolute = absolute != ''
    if not name:
        return None, 'Vui lòng nhập tên mức vi phạm.'
    if has_relative == has_absolute:
        return None, 'Mỗi mức vi phạm chỉ được nhập một hình thức xử phạt.'

    try:
        if has_relative:
            value = int(relative)
            if value < 0 or value > 100:
                raise ValueError
            return (name, str(value), '', description), ''
        value = int(absolute)
        if value < 0 or value > 10:
            raise ValueError
        return (name, '', str(value), description), ''
    except ValueError:
        return None, 'Xử phạt tương đối phải từ 0-100, xử phạt tuyệt đối phải từ 0-10.'


def _score_config_status(config, now):
    if now < config.thoi_gian_bat_dau:
        return 'Chưa đến hạn', 'status-pending'
    if config.thoi_gian_bat_dau <= now <= config.thoi_gian_ket_thuc:
        return 'Đang mở', 'status-handled'
    return 'Đã hết hạn', 'status-denied'


@chuyen_vien_he_thong_required
def component_score_time_config(request):
    error = ''
    if request.method == 'POST':
        hoc_ky_id = request.POST.get('hoc_ky', '')
        bat_dau = _parse_datetime_local(request.POST.get('thoi_gian_bat_dau', ''))
        ket_thuc = _parse_datetime_local(request.POST.get('thoi_gian_ket_thuc', ''))
        mo_dong_thu_cong = request.POST.get('mo_dong_thu_cong') == 'on'
        ghi_chu = request.POST.get('ghi_chu', '').strip()

        if not hoc_ky_id or not bat_dau or not ket_thuc or bat_dau >= ket_thuc:
            error = 'Vui lòng nhập đầy đủ thời gian hợp lệ.'
        else:
            hoc_ky = get_object_or_404(HocKy, ma_hoc_ky=hoc_ky_id)
            HanNhapDiemTp.objects.create(
                ma_han_diem_tp=_next_score_config_id(),
                hoc_ky=hoc_ky,
                thoi_gian_bat_dau=bat_dau,
                thoi_gian_ket_thuc=ket_thuc,
                trang_thai='Mở thủ công' if mo_dong_thu_cong else 'Tự động',
            )
            return redirect('component_score_time_config')

    now = timezone.localtime()
    config_rows = []
    configs = (
        HanNhapDiemTp.objects
        .select_related('hoc_ky')
        .order_by('-thoi_gian_bat_dau')
    )
    for index, config in enumerate(configs, start=1):
        status_text, status_class = _score_config_status(config, now)
        config_rows.append({
            'stt': index,
            'hoc_ky': config.hoc_ky,
            'thoi_gian_bat_dau': config.thoi_gian_bat_dau,
            'thoi_gian_ket_thuc': config.thoi_gian_ket_thuc,
            'status_text': status_text,
            'status_class': status_class,
        })

    return render(request, 'HTKT/component_score_time_config.html', _base_context(request,
        hoc_ky_options=HocKy.objects.order_by('-nam_hoc', 'ten_hoc_ky'),
        config_rows=config_rows,
        error=error,
        active_nav='system_config',
    ))


@chuyen_vien_he_thong_required
def grade_column_weight_config(request):
    error = ''
    form_data = {}
    if request.method == 'POST':
        hoc_phan_id = request.POST.get('hoc_phan', '')
        thoi_han_bat_dau_nhap = _parse_date(request.POST.get('thoi_han_bat_dau_nhap', ''))
        ten_phien_ban = request.POST.get('ten_phien_ban', '').strip()
        final_weight = request.POST.get('final_weight', '0')
        final_description = request.POST.get('final_description', '').strip()
        column_names = request.POST.getlist('column_name')
        column_weights = request.POST.getlist('column_weight')
        column_descriptions = request.POST.getlist('column_description')
        form_data = {
            'hoc_phan': hoc_phan_id,
            'thoi_han_bat_dau_nhap': request.POST.get('thoi_han_bat_dau_nhap', ''),
            'ten_phien_ban': ten_phien_ban,
            'final_weight': final_weight,
            'final_description': final_description,
        }

        try:
            final_weight_value = int(final_weight)
            extra_columns = []
            total_weight = final_weight_value
            for name, weight, description in zip(column_names, column_weights, column_descriptions):
                name = name.strip()
                if not name:
                    continue
                weight_value = int(weight)
                total_weight += weight_value
                extra_columns.append({
                    'name': name,
                    'weight': weight_value,
                    'description': description.strip(),
                })
        except ValueError:
            total_weight = -1
            extra_columns = []

        if not hoc_phan_id or not thoi_han_bat_dau_nhap or not ten_phien_ban:
            error = 'Vui lòng nhập đầy đủ thông tin học phần.'
        elif total_weight != 100:
            error = 'Tổng trọng số các cột điểm phải bằng 100%.'
        else:
            hoc_phan = get_object_or_404(HocPhan, ma_hoc_phan=hoc_phan_id)
            start_at = timezone.make_aware(datetime.combine(thoi_han_bat_dau_nhap, datetime.min.time()))
            config = PhienBanCotDiem.objects.create(
                ma_phien_ban=_next_grade_column_config_id(),
                hoc_phan=hoc_phan,
                ten_phien_ban=ten_phien_ban,
                thoi_gian_ap_dung=start_at,
                trang_thai='Đang áp dụng',
            )
            CauHinhCotDiemC.objects.create(
                ma_cot_diem_ck=_next_final_grade_column_id(),
                phien_ban=config,
                trong_so=final_weight_value,
                mo_ta=final_description,
            )
            for column in extra_columns:
                CauHinhCotDiemT.objects.create(
                    ma_cot_diem_tp=_next_grade_column_id(),
                    phien_ban=config,
                    ten_cot_diem=column['name'],
                    trong_so=column['weight'],
                    mo_ta=column['description'],
                )
            return redirect('grade_column_weight_config')

    configs = (
        PhienBanCotDiem.objects
        .select_related('hoc_phan')
        .prefetch_related('cot_diem_thanh_phan', 'cot_diem_cuoi_ky')
        .order_by('-thoi_gian_ap_dung')[:10]
    )

    return render(request, 'HTKT/grade_column_weight_config.html', _base_context(request,
        hoc_phan_options=HocPhan.objects.order_by('ma_hoc_phan'),
        configs=configs,
        error=error,
        form_data=form_data,
        active_nav='system_config',
    ))


@chuyen_vien_he_thong_required
def violation_penalty_config(request):
    error = ''
    if request.method == 'POST':
        names = request.POST.getlist('violation_name')
        relative_values = request.POST.getlist('relative_penalty')
        absolute_values = request.POST.getlist('absolute_penalty')
        descriptions = request.POST.getlist('description')
        rows_to_create = []

        for index, name in enumerate(names):
            name = name.strip()
            relative = relative_values[index].strip() if index < len(relative_values) else ''
            absolute = absolute_values[index].strip() if index < len(absolute_values) else ''
            description = descriptions[index].strip() if index < len(descriptions) else ''

            if not name and not relative and not absolute and not description:
                continue

            has_relative = relative != ''
            has_absolute = absolute != ''
            if not name:
                error = 'Vui lòng nhập tên mức vi phạm.'
                break
            if has_relative == has_absolute:
                error = 'Mỗi mức vi phạm chỉ được nhập một hình thức xử phạt.'
                break

            try:
                if has_relative:
                    value = int(relative)
                    if value < 0 or value > 100:
                        raise ValueError
                    rows_to_create.append((name, str(value), '', description))
                else:
                    value = int(absolute)
                    if value < 0 or value > 10:
                        raise ValueError
                    rows_to_create.append((name, '', str(value), description))
            except ValueError:
                error = 'Xử phạt tương đối phải từ 0-100, xử phạt tuyệt đối phải từ 0-10.'
                break

        if not error:
            for name, relative, absolute, description in rows_to_create:
                CauHinhViPhamQuyChe.objects.create(
                    ma_cau_hinh_vi_pham=_next_violation_penalty_id(),
                    ten_vi_pham=name,
                    muc_xu_phat_tuong_doi=relative,
                    muc_xu_phat_tuyet_doi=absolute,
                    mo_ta=description,
                )
            return redirect('violation_penalty_config')

    return render(request, 'HTKT/violation_penalty_config.html', _base_context(request,
        error=error,
        active_nav='system_config',
    ))


@chuyen_vien_he_thong_required
def violation_penalty_config(request):
    error = ''
    if request.method == 'POST':
        action = request.POST.get('action', 'save')
        if action == 'delete':
            penalty_id = request.POST.get('penalty_id', '')
            CauHinhViPhamQuyChe.objects.filter(ma_cau_hinh_vi_pham=penalty_id).delete()
            return redirect('violation_penalty_config')

        ids = request.POST.getlist('penalty_id')
        names = request.POST.getlist('violation_name')
        relative_values = request.POST.getlist('relative_penalty')
        absolute_values = request.POST.getlist('absolute_penalty')
        descriptions = request.POST.getlist('description')
        rows_to_save = []

        for index, name in enumerate(names):
            relative = relative_values[index] if index < len(relative_values) else ''
            absolute = absolute_values[index] if index < len(absolute_values) else ''
            description = descriptions[index] if index < len(descriptions) else ''
            row_data, row_error = _validate_penalty_row(name, relative, absolute, description)
            if row_error:
                error = row_error
                break
            if row_data:
                penalty_id = ids[index].strip() if index < len(ids) else ''
                rows_to_save.append((penalty_id, *row_data))

        if not error:
            for penalty_id, name, relative, absolute, description in rows_to_save:
                if penalty_id:
                    CauHinhViPhamQuyChe.objects.filter(ma_cau_hinh_vi_pham=penalty_id).update(
                        ten_vi_pham=name,
                        muc_xu_phat_tuong_doi=relative,
                        muc_xu_phat_tuyet_doi=absolute,
                        mo_ta=description,
                    )
                    continue
                CauHinhViPhamQuyChe.objects.create(
                    ma_cau_hinh_vi_pham=_next_violation_penalty_id(),
                    ten_vi_pham=name,
                    muc_xu_phat_tuong_doi=relative,
                    muc_xu_phat_tuyet_doi=absolute,
                    mo_ta=description,
                )
            return redirect('violation_penalty_config')

    return render(request, 'HTKT/violation_penalty_config.html', _base_context(request,
        error=error,
        penalty_rows=CauHinhViPhamQuyChe.objects.order_by('ma_cau_hinh_vi_pham'),
        active_nav='system_config',
    ))


def _current_giang_vien(user):
    giang_vien = GiangVien.objects.filter(user=user).first()
    if giang_vien:
        return giang_vien
    giang_vien = GiangVien.objects.filter(ma_giang_vien=user.username).first()
    return giang_vien or GiangVien.objects.order_by('ma_giang_vien').first()


def _next_component_score_id():
    prefix = 'DTP'
    last_id = (
        DiemThanhPhan.objects
        .filter(ma_diem_tp__startswith=prefix)
        .order_by('-ma_diem_tp')
        .values_list('ma_diem_tp', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = DiemThanhPhan.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_final_exam_score_id():
    prefix = 'DT'
    last_id = (
        DiemThi.objects
        .filter(ma_diem_thi__startswith=prefix)
        .order_by('-ma_diem_thi')
        .values_list('ma_diem_thi', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = DiemThi.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_final_entry_id():
    prefix = 'NDCK'
    last_id = (
        NhapDiemCuoiKy.objects
        .filter(ma_nhap_diem__startswith=prefix)
        .order_by('-ma_nhap_diem')
        .values_list('ma_nhap_diem', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = NhapDiemCuoiKy.objects.count() + 1
    return f'{prefix}{number:03d}'


def _next_staff_change_id():
    prefix = 'TDCT'
    last_id = (
        ThayDoiCoiThi.objects
        .filter(ma_thay_doi__startswith=prefix)
        .order_by('-ma_thay_doi')
        .values_list('ma_thay_doi', flat=True)
        .first()
    )
    if not last_id:
        return f'{prefix}001'
    try:
        number = int(last_id.replace(prefix, '')) + 1
    except ValueError:
        number = ThayDoiCoiThi.objects.count() + 1
    return f'{prefix}{number:03d}'


def _xlsx_col_name(index):
    name = ''
    while index:
        index, remainder = divmod(index - 1, 26)
        name = chr(65 + remainder) + name
    return name


def _xlsx_text_cell(column, row, value):
    safe_value = escape('' if value is None else str(value))
    return f'<c r="{column}{row}" t="inlineStr"><is><t>{safe_value}</t></is></c>'


def _build_component_score_workbook(headers, rows):
    output = BytesIO()
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>''')
        archive.writestr('_rels/.rels', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>''')
        archive.writestr('xl/_rels/workbook.xml.rels', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>''')
        archive.writestr('xl/workbook.xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets><sheet name="Nhap diem thanh phan" sheetId="1" r:id="rId1"/></sheets>
</workbook>''')
        archive.writestr('xl/styles.xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>
  <fills count="1"><fill><patternFill patternType="none"/></fill></fills>
  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>
</styleSheet>''')

        sheet_rows = []
        all_rows = [headers] + rows
        for row_index, values in enumerate(all_rows, start=1):
            cells = [
                _xlsx_text_cell(_xlsx_col_name(col_index), row_index, value)
                for col_index, value in enumerate(values, start=1)
            ]
            sheet_rows.append(f'<row r="{row_index}">{"".join(cells)}</row>')
        archive.writestr('xl/worksheets/sheet1.xml', f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>{''.join(sheet_rows)}</sheetData>
</worksheet>''')
    output.seek(0)
    return output.getvalue()


@giang_vien_required
def component_score_entry(request):
    giang_vien = _current_giang_vien(request.user)
    selected_hoc_ky = request.POST.get('hoc_ky', request.GET.get('hoc_ky', ''))
    selected_lop_hp = request.POST.get('lop_hp', request.GET.get('lop_hp', ''))
    keyword = request.GET.get('q', '').strip()
    message = ''

    lop_hp_qs = LopHocPhan.objects.select_related('hoc_phan', 'hoc_ky').filter(giang_vien=giang_vien)
    if selected_hoc_ky:
        lop_hp_qs = lop_hp_qs.filter(hoc_ky_id=selected_hoc_ky)

    lop_hp_options = list(lop_hp_qs.order_by('ma_lop_hp'))
    if not selected_lop_hp and lop_hp_options:
        selected_lop_hp = lop_hp_options[0].ma_lop_hp

    selected_class = None
    component_columns = []
    student_rows = []
    can_edit_scores = True

    if selected_lop_hp:
        selected_class = get_object_or_404(lop_hp_qs, ma_lop_hp=selected_lop_hp)
        can_edit_scores = _component_score_window_open(selected_class)
        latest_version = (
            PhienBanCotDiem.objects
            .filter(hoc_phan=selected_class.hoc_phan)
            .order_by('-thoi_gian_ap_dung', '-ma_phien_ban')
            .first()
        )
        if latest_version:
            component_columns = list(latest_version.cot_diem_thanh_phan.order_by('ma_cot_diem_tp'))

        registrations = (
            DangKyLopHp.objects
            .filter(lop_hp=selected_class)
            .select_related('sinh_vien__lop')
            .order_by('sinh_vien__ma_sinh_vien')
        )
        if keyword:
            registrations = registrations.filter(
                Q(sinh_vien__ma_sinh_vien__icontains=keyword)
                | Q(sinh_vien__ho_ten__icontains=keyword)
            )

        if request.method == 'POST':
            if not can_edit_scores:
                return redirect(f'/nhap-diem-thanh-phan/?hoc_ky={selected_class.hoc_ky_id}&lop_hp={selected_class.ma_lop_hp}&score_error=closed')
            for registration in registrations:
                for column in component_columns:
                    field_name = f'score_{registration.ma_dang_ky}_{column.ma_cot_diem_tp}'
                    value = request.POST.get(field_name, '').strip()
                    if value == '':
                        continue
                    score_value = _parse_score(value)
                    if score_value is None:
                        return redirect(f'/nhap-diem-thanh-phan/?hoc_ky={selected_class.hoc_ky_id}&lop_hp={selected_class.ma_lop_hp}&score_error=invalid')
                    score, _ = DiemThanhPhan.objects.get_or_create(
                        dang_ky=registration,
                        cot_diem=column,
                        defaults={'ma_diem_tp': _next_component_score_id()},
                    )
                    score.diem = score_value
                    score.save()
            return redirect(f'/nhap-diem-thanh-phan/?hoc_ky={selected_class.hoc_ky_id}&lop_hp={selected_class.ma_lop_hp}&saved=1')

        existing_scores = {
            (score.dang_ky_id, score.cot_diem_id): score.diem
            for score in DiemThanhPhan.objects.filter(dang_ky__in=registrations, cot_diem__in=component_columns)
        }
        for index, registration in enumerate(registrations, start=1):
            score_values = []
            for column in component_columns:
                score_values.append({
                    'field_name': f'score_{registration.ma_dang_ky}_{column.ma_cot_diem_tp}',
                    'value': existing_scores.get((registration.ma_dang_ky, column.ma_cot_diem_tp), ''),
                })
            student_rows.append({
                'stt': index,
                'registration': registration,
                'scores': score_values,
            })

    if request.GET.get('saved') == '1':
        message = 'Lưu điểm thành phần thành công.'

    if request.GET.get('score_error') == 'closed':
        message = 'Đã hết thời gian nhập điểm thành phần.'
    elif request.GET.get('score_error') == 'invalid':
        message = 'Điểm nhập phải là số từ 0 đến 10.'

    class_rows = []
    for index, lop_hp in enumerate(lop_hp_options, start=1):
        total = DangKyLopHp.objects.filter(lop_hp=lop_hp).count()
        latest_version = (
            PhienBanCotDiem.objects
            .filter(hoc_phan=lop_hp.hoc_phan)
            .order_by('-thoi_gian_ap_dung', '-ma_phien_ban')
            .first()
        )
        component_column_count = latest_version.cot_diem_thanh_phan.count() if latest_version else 0
        expected_score_count = total * component_column_count
        score_count = (
            DiemThanhPhan.objects
            .filter(dang_ky__lop_hp=lop_hp, diem__isnull=False)
            .count()
        )
        if not expected_score_count or score_count == 0:
            status = 'Chưa nhập'
            status_class = 'status-muted'
        elif score_count < expected_score_count:
            status = 'Chưa nhập đủ'
            status_class = 'status-progress'
        else:
            status = 'Đã nhập đủ'
            status_class = 'status-done'
        class_rows.append({
            'stt': index,
            'lop_hp': lop_hp,
            'total': total,
            'status': status,
            'status_class': status_class,
        })

    return render(request, 'HTKT/component_score_entry.html', _base_context(request,
        hoc_ky_options=HocKy.objects.order_by('-nam_hoc', 'ten_hoc_ky'),
        lop_hp_options=lop_hp_options,
        class_rows=class_rows,
        selected_class=selected_class,
        component_columns=component_columns,
        student_rows=student_rows,
        filters={
            'hoc_ky': selected_hoc_ky,
            'lop_hp': selected_lop_hp,
            'q': keyword,
        },
        message=message,
        can_edit_scores=can_edit_scores,
        active_nav='component_score',
    ))


@giang_vien_required
def component_score_template_download(request):
    giang_vien = _current_giang_vien(request.user)
    lop_hp_id = request.GET.get('lop_hp', '')
    lop_hp = get_object_or_404(
        LopHocPhan.objects.select_related('hoc_phan', 'hoc_ky'),
        ma_lop_hp=lop_hp_id,
        giang_vien=giang_vien,
    )
    version = (
        PhienBanCotDiem.objects
        .filter(hoc_phan=lop_hp.hoc_phan)
        .order_by('-thoi_gian_ap_dung', '-ma_phien_ban')
        .first()
    )
    component_columns = list(version.cot_diem_thanh_phan.order_by('ma_cot_diem_tp')) if version else []
    headers = ['STT', 'MaDangKy', 'Mã sinh viên', 'Họ và tên']
    headers.extend([column.ten_cot_diem for column in component_columns])
    headers.append('Ghi chú')

    rows = []
    registrations = (
        DangKyLopHp.objects
        .filter(lop_hp=lop_hp)
        .select_related('sinh_vien')
        .order_by('sinh_vien__ma_sinh_vien')
    )
    existing_scores = {
        (score.dang_ky_id, score.cot_diem_id): score.diem
        for score in DiemThanhPhan.objects.filter(dang_ky__in=registrations, cot_diem__in=component_columns)
    }
    for index, registration in enumerate(registrations, start=1):
        row = [
            index,
            registration.ma_dang_ky,
            registration.sinh_vien.ma_sinh_vien,
            registration.sinh_vien.ho_ten,
        ]
        for column in component_columns:
            row.append(existing_scores.get((registration.ma_dang_ky, column.ma_cot_diem_tp), ''))
        row.append('')
        rows.append(row)

    workbook = _build_component_score_workbook(headers, rows)
    filename = f'Diem_thanh_phan_{lop_hp.hoc_phan.ma_hoc_phan}_{lop_hp.hoc_ky.ma_hoc_ky}_{lop_hp.ma_lop_hp}.xlsx'
    response = HttpResponse(
        workbook,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    response['Content-Length'] = str(len(workbook))
    return response


def _xlsx_column_index(cell_ref):
    letters = ''.join(ch for ch in cell_ref if ch.isalpha())
    index = 0
    for letter in letters:
        index = index * 26 + (ord(letter.upper()) - 64)
    return index


def _read_xlsx_rows(file_obj):
    ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    try:
        with ZipFile(file_obj) as archive:
            shared_strings = []
            if 'xl/sharedStrings.xml' in archive.namelist():
                shared_root = ElementTree.fromstring(archive.read('xl/sharedStrings.xml'))
                for item in shared_root.findall('main:si', ns):
                    text_parts = [node.text or '' for node in item.findall('.//main:t', ns)]
                    shared_strings.append(''.join(text_parts))

            sheet_root = ElementTree.fromstring(archive.read('xl/worksheets/sheet1.xml'))
    except (BadZipFile, KeyError, ElementTree.ParseError):
        return None

    rows = []
    for row in sheet_root.findall('.//main:sheetData/main:row', ns):
        values = {}
        max_col = 0
        for cell in row.findall('main:c', ns):
            ref = cell.attrib.get('r', '')
            col_index = _xlsx_column_index(ref)
            max_col = max(max_col, col_index)
            cell_type = cell.attrib.get('t')
            value = ''
            if cell_type == 'inlineStr':
                text_node = cell.find('.//main:t', ns)
                value = text_node.text if text_node is not None else ''
            else:
                value_node = cell.find('main:v', ns)
                if value_node is not None:
                    value = value_node.text or ''
                    if cell_type == 's':
                        try:
                            value = shared_strings[int(value)]
                        except (IndexError, ValueError):
                            value = ''
            values[col_index] = value
        if max_col:
            rows.append([values.get(index, '') for index in range(1, max_col + 1)])
    return rows


@giang_vien_required
def component_score_excel_upload(request):
    giang_vien = _current_giang_vien(request.user)
    lop_hp_id = request.POST.get('lop_hp', '')
    lop_hp = get_object_or_404(
        LopHocPhan.objects.select_related('hoc_phan', 'hoc_ky'),
        ma_lop_hp=lop_hp_id,
        giang_vien=giang_vien,
    )
    redirect_url = f'/nhap-diem-thanh-phan/?hoc_ky={lop_hp.hoc_ky_id}&lop_hp={lop_hp.ma_lop_hp}'
    if not _component_score_window_open(lop_hp):
        return redirect(f'{redirect_url}&score_error=closed')

    upload = request.FILES.get('excel_file')
    if not upload or not upload.name.lower().endswith('.xlsx') or upload.size > 5 * 1024 * 1024:
        return redirect(f'{redirect_url}&excel_error=1')

    rows = _read_xlsx_rows(upload)
    if not rows or len(rows) < 2:
        return redirect(f'{redirect_url}&excel_error=extract')

    headers = [str(value).strip() for value in rows[0]]
    try:
        registration_col = headers.index('MaDangKy')
    except ValueError:
        return redirect(f'{redirect_url}&excel_error=format')

    version = (
        PhienBanCotDiem.objects
        .filter(hoc_phan=lop_hp.hoc_phan)
        .order_by('-thoi_gian_ap_dung', '-ma_phien_ban')
        .first()
    )
    component_columns = list(version.cot_diem_thanh_phan.order_by('ma_cot_diem_tp')) if version else []
    column_map = {}
    for column in component_columns:
        if column.ten_cot_diem not in headers:
            return redirect(f'{redirect_url}&excel_error=format')
        column_map[headers.index(column.ten_cot_diem)] = column

    registrations = {
        registration.ma_dang_ky: registration
        for registration in DangKyLopHp.objects.filter(lop_hp=lop_hp)
    }
    imported_count = 0
    for row in rows[1:]:
        registration_id = str(row[registration_col]).strip() if registration_col < len(row) else ''
        registration = registrations.get(registration_id)
        if not registration:
            continue
        for col_index, column in column_map.items():
            raw_value = str(row[col_index]).strip() if col_index < len(row) else ''
            if raw_value == '':
                continue
            score_value = _parse_score(raw_value)
            if score_value is None:
                return redirect(f'{redirect_url}&excel_error=extract')
            score, _ = DiemThanhPhan.objects.get_or_create(
                dang_ky=registration,
                cot_diem=column,
                defaults={'ma_diem_tp': _next_component_score_id()},
            )
            score.diem = score_value
            score.save()
            imported_count += 1

    if imported_count == 0:
        return redirect(f'{redirect_url}&excel_error=extract')
    return redirect(f'{redirect_url}&excel_success={imported_count}')


def _final_exam_column(hoc_phan):
    version = (
        PhienBanCotDiem.objects
        .filter(hoc_phan=hoc_phan)
        .order_by('-thoi_gian_ap_dung', '-ma_phien_ban')
        .first()
    )
    return version.cot_diem_cuoi_ky.first() if version else None


def _final_exam_students(lop_hp, keyword=''):
    qs = (
        SinhVienDuThi.objects
        .filter(dang_ky__lop_hp=lop_hp)
        .select_related('dang_ky__sinh_vien')
        .order_by('so_bao_danh', 'dang_ky__sinh_vien__ma_sinh_vien')
    )
    if keyword:
        qs = qs.filter(
            Q(so_bao_danh__icontains=keyword)
            | Q(dang_ky__sinh_vien__ma_sinh_vien__icontains=keyword)
            | Q(dang_ky__sinh_vien__ho_ten__icontains=keyword)
        )
    return qs


def _final_exam_class_status(lop_hp):
    final_column = _final_exam_column(lop_hp.hoc_phan)
    student_count = SinhVienDuThi.objects.filter(dang_ky__lop_hp=lop_hp).count()
    if not final_column or not student_count:
        return 'Chưa nhập', 'status-muted', False, False

    entries = NhapDiemCuoiKy.objects.filter(diem_thi__dang_ky__lop_hp=lop_hp, diem_thi__cot_diem_ck=final_column)
    lan1_count = entries.filter(nhap_lan_1__isnull=False).count()
    lan2_count = entries.filter(nhap_lan_2__isnull=False).count()
    final_count = entries.filter(diem_cuoi_cung__isnull=False).count()

    lan1_done = lan1_count >= student_count
    final_done = final_count >= student_count
    if final_done:
        return 'Đã nhập', 'status-done', True, True
    if lan1_done and lan2_count:
        return 'Chưa hoàn thành', 'status-progress', True, False
    if lan1_done:
        return 'Đã nhập lần 1', 'status-progress', True, False
    if lan1_count:
        return 'Chưa nhập đủ', 'status-progress', False, False
    return 'Chưa nhập', 'status-muted', False, False


def _final_exam_phach_items(tui_phach, keyword=''):
    qs = (
        MaPhach.objects
        .filter(tui_phach=tui_phach)
        .select_related(
            'du_thi__dang_ky__lop_hp__hoc_phan',
            'du_thi__dang_ky__sinh_vien',
        )
        .order_by('so_phach', 'ma_phach')
    )
    if keyword:
        qs = qs.filter(Q(so_phach__icontains=keyword) | Q(ma_phach__icontains=keyword))
    return qs


def _final_exam_phach_bag_status(tui_phach):
    phach_count = MaPhach.objects.filter(tui_phach=tui_phach).count()
    if not phach_count:
        return 'Chưa nhập', 'status-muted', False, False

    entries = NhapDiemCuoiKy.objects.filter(ma_phach__tui_phach=tui_phach)
    lan1_count = entries.filter(nhap_lan_1__isnull=False).count()
    lan2_count = entries.filter(nhap_lan_2__isnull=False).count()
    final_count = entries.filter(diem_cuoi_cung__isnull=False).count()

    lan1_done = lan1_count >= phach_count
    final_done = final_count >= phach_count
    if final_done:
        return 'Đã nhập', 'status-done', True, True
    if lan1_done and lan2_count:
        return 'Chưa hoàn thành', 'status-progress', True, False
    if lan1_done:
        return 'Đã nhập lần 1', 'status-progress', True, False
    if lan1_count:
        return 'Chưa nhập đủ', 'status-progress', False, False
    return 'Chưa nhập', 'status-muted', False, False


def _final_score_entry_for_phach(ma_phach, final_column):
    diem_thi, _ = DiemThi.objects.get_or_create(
        dang_ky=ma_phach.du_thi.dang_ky,
        cot_diem_ck=final_column,
        defaults={'ma_diem_thi': _next_final_exam_score_id()},
    )
    entry = NhapDiemCuoiKy.objects.filter(ma_phach=ma_phach).first()
    if not entry:
        entry = NhapDiemCuoiKy.objects.filter(diem_thi=diem_thi).first()
    if not entry:
        entry = NhapDiemCuoiKy.objects.create(
            ma_nhap_diem=_next_final_entry_id(),
            ma_phach=ma_phach,
            diem_thi=diem_thi,
        )
    else:
        update_fields = []
        if not entry.ma_phach_id:
            entry.ma_phach = ma_phach
            update_fields.append('ma_phach')
        if not entry.diem_thi_id:
            entry.diem_thi = diem_thi
            update_fields.append('diem_thi')
        if update_fields:
            entry.save(update_fields=update_fields)
    return entry, diem_thi


@giang_vien_or_khao_thi_required
def final_score_entry(request):
    is_teacher = _is_giang_vien(request.user)
    giang_vien = _current_giang_vien(request.user) if is_teacher else None
    selected_list = request.POST.get('lop_hp', request.GET.get('lop_hp', ''))
    keyword = request.GET.get('q', '').strip()
    saved = request.GET.get('saved', '')
    score_error = request.GET.get('score_error', '')

    class_qs = LopHocPhan.objects.select_related('hoc_phan', 'hoc_ky')
    if is_teacher:
        class_qs = class_qs.filter(giang_vien=giang_vien)

    candidate_classes = []
    for lop_hp in class_qs.order_by('ma_lop_hp'):
        if not SinhVienDuThi.objects.filter(dang_ky__lop_hp=lop_hp).exists():
            continue
        if MaPhach.objects.filter(du_thi__dang_ky__lop_hp=lop_hp).exists():
            continue
        status, status_class, lan1_done, final_locked = _final_exam_class_status(lop_hp)
        if not is_teacher and not lan1_done:
            continue
        if is_teacher and lan1_done:
            status = 'Đã nhập'
            status_class = 'status-done'
        candidate_classes.append({
            'lop_hp': lop_hp,
            'status': status,
            'status_class': status_class,
            'final_locked': final_locked,
        })

    if not selected_list and candidate_classes:
        selected_list = candidate_classes[0]['lop_hp'].ma_lop_hp

    selected_class = None
    students = []
    final_locked = False
    input_locked = False
    lan2_started = False
    if selected_list:
        allowed_ids = [item['lop_hp'].ma_lop_hp for item in candidate_classes]
        selected_class = get_object_or_404(class_qs, ma_lop_hp=selected_list)
        if selected_class.ma_lop_hp not in allowed_ids:
            raise PermissionDenied
        final_column = _final_exam_column(selected_class.hoc_phan)
        status, _, lan1_done, final_locked = _final_exam_class_status(selected_class)
        input_locked = final_locked or (is_teacher and lan1_done)
        student_qs = _final_exam_students(selected_class, keyword)

        if request.method == 'POST' and final_column and not input_locked:
            for du_thi in student_qs:
                score1_field = f'lan1_{du_thi.ma_du_thi}'
                score2_field = f'lan2_{du_thi.ma_du_thi}'
                final_field = f'final_{du_thi.ma_du_thi}'
                score1_value = request.POST.get(score1_field, '').strip()
                score2_value = request.POST.get(score2_field, '').strip()
                final_value = request.POST.get(final_field, '').strip()
                diem_thi, _ = DiemThi.objects.get_or_create(
                    dang_ky=du_thi.dang_ky,
                    cot_diem_ck=final_column,
                    defaults={'ma_diem_thi': _next_final_exam_score_id()},
                )
                entry, _ = NhapDiemCuoiKy.objects.get_or_create(
                    diem_thi=diem_thi,
                    defaults={'ma_nhap_diem': _next_final_entry_id()},
                )
                if is_teacher and score1_value != '':
                    score1 = _parse_score(score1_value)
                    if score1 is None:
                        return redirect(f'/nhap-diem-ket-thuc/?lop_hp={selected_class.ma_lop_hp}&score_error=invalid')
                    entry.nhap_lan_1 = score1
                elif not is_teacher:
                    if score2_value != '':
                        score2 = _parse_score(score2_value)
                        if score2 is None:
                            return redirect(f'/nhap-diem-ket-thuc/?lop_hp={selected_class.ma_lop_hp}&score_error=invalid')
                        entry.nhap_lan_2 = score2
                    if entry.nhap_lan_1 is not None and entry.nhap_lan_2 is not None:
                        difference = abs(entry.nhap_lan_1 - entry.nhap_lan_2)
                        if difference == 0:
                            entry.diem_cuoi_cung = entry.nhap_lan_2
                    if final_value != '':
                        final_score_value = _parse_score(final_value)
                        if final_score_value is None:
                            return redirect(f'/nhap-diem-ket-thuc/?lop_hp={selected_class.ma_lop_hp}&score_error=invalid')
                        entry.diem_cuoi_cung = final_score_value
                    if entry.diem_cuoi_cung is not None:
                        diem_thi.diem = entry.diem_cuoi_cung
                        diem_thi.save(update_fields=['diem'])
                entry.save()
            return redirect(f'/nhap-diem-ket-thuc/?lop_hp={selected_class.ma_lop_hp}&saved=1')

        entries = {
            item.diem_thi.dang_ky_id: item
            for item in NhapDiemCuoiKy.objects.filter(
                diem_thi__dang_ky__lop_hp=selected_class,
                diem_thi__cot_diem_ck=final_column,
            ).select_related('diem_thi')
        } if final_column else {}
        lan2_started = any(entry.nhap_lan_2 is not None for entry in entries.values())
        for index, du_thi in enumerate(student_qs, start=1):
            entry = entries.get(du_thi.dang_ky_id)
            lan1 = entry.nhap_lan_1 if entry and entry.nhap_lan_1 is not None else ''
            lan2 = entry.nhap_lan_2 if entry and entry.nhap_lan_2 is not None else ''
            difference = ''
            final_score = entry.diem_cuoi_cung if entry and entry.diem_cuoi_cung is not None else ''
            if lan1 != '' and lan2 != '':
                difference = abs(lan1 - lan2)
            students.append({
                'stt': index,
                'du_thi': du_thi,
                'lan1': lan1,
                'lan2': lan2,
                'difference': difference,
                'final_score': final_score,
                'needs_final': difference != '' and difference != 0 and not final_locked,
            })

    return render(request, 'HTKT/final_score_entry.html', _base_context(request,
        is_teacher=is_teacher,
        class_rows=candidate_classes,
        selected_class=selected_class,
        students=students,
        final_locked=final_locked,
        input_locked=input_locked,
        lan2_started=lan2_started,
        saved=saved,
        score_error=score_error,
        filters={'lop_hp': selected_list, 'q': keyword},
        active_nav='final_score',
    ))


@giang_vien_or_khao_thi_required
def final_score_by_phach_entry(request):
    is_teacher = _is_giang_vien(request.user)
    giang_vien = _current_giang_vien(request.user) if is_teacher else None
    selected_bag_id = request.POST.get('tui_phach', request.GET.get('tui_phach', ''))
    keyword = request.GET.get('q', '').strip()
    saved = request.GET.get('saved', '')
    score_error = request.GET.get('score_error', '')

    bag_qs = TuiPhach.objects.select_related('tui_bai_thi__ca_thi__lich_thi__hoc_phan')
    if is_teacher:
        phach_bag_ids = (
            PhanCongChamThi.objects
            .filter(giang_vien=giang_vien)
            .values_list('tui_phach_id', flat=True)
            .distinct()
        )
        bag_qs = bag_qs.filter(ma_tui_phach__in=phach_bag_ids)

    candidate_bags = []
    for tui_phach in bag_qs.order_by('ma_tui_phach'):
        if not MaPhach.objects.filter(tui_phach=tui_phach).exists():
            continue
        status, status_class, lan1_done, final_locked = _final_exam_phach_bag_status(tui_phach)
        if not is_teacher and not lan1_done:
            continue
        if is_teacher and lan1_done:
            status = 'Đã nhập'
            status_class = 'status-done'
        candidate_bags.append({
            'tui_phach': tui_phach,
            'hoc_phan': tui_phach.tui_bai_thi.ca_thi.lich_thi.hoc_phan,
            'status': status,
            'status_class': status_class,
            'final_locked': final_locked,
        })

    if not selected_bag_id and candidate_bags:
        selected_bag_id = candidate_bags[0]['tui_phach'].ma_tui_phach

    selected_bag = None
    selected_hoc_phan = None
    phach_rows = []
    final_locked = False
    input_locked = False
    lan2_started = False
    if selected_bag_id:
        allowed_ids = [item['tui_phach'].ma_tui_phach for item in candidate_bags]
        selected_bag = get_object_or_404(bag_qs, ma_tui_phach=selected_bag_id)
        if selected_bag.ma_tui_phach not in allowed_ids:
            raise PermissionDenied
        selected_hoc_phan = selected_bag.tui_bai_thi.ca_thi.lich_thi.hoc_phan
        final_column = _final_exam_column(selected_hoc_phan)
        _, _, lan1_done, final_locked = _final_exam_phach_bag_status(selected_bag)
        input_locked = final_locked or (is_teacher and lan1_done)
        ma_phach_qs = _final_exam_phach_items(selected_bag, keyword)

        if request.method == 'POST' and final_column and not input_locked:
            for ma_phach in ma_phach_qs:
                score1_value = request.POST.get(f'lan1_{ma_phach.ma_phach}', '').strip()
                score2_value = request.POST.get(f'lan2_{ma_phach.ma_phach}', '').strip()
                final_value = request.POST.get(f'final_{ma_phach.ma_phach}', '').strip()
                entry, diem_thi = _final_score_entry_for_phach(ma_phach, final_column)
                if is_teacher and score1_value != '':
                    score1 = _parse_score(score1_value)
                    if score1 is None:
                        return redirect(f'/nhap-diem-ket-thuc-theo-phach/?tui_phach={selected_bag.ma_tui_phach}&score_error=invalid')
                    entry.nhap_lan_1 = score1
                elif not is_teacher:
                    if score2_value != '':
                        score2 = _parse_score(score2_value)
                        if score2 is None:
                            return redirect(f'/nhap-diem-ket-thuc-theo-phach/?tui_phach={selected_bag.ma_tui_phach}&score_error=invalid')
                        entry.nhap_lan_2 = score2
                    if entry.nhap_lan_1 is not None and entry.nhap_lan_2 is not None:
                        difference = abs(entry.nhap_lan_1 - entry.nhap_lan_2)
                        if difference == 0:
                            entry.diem_cuoi_cung = entry.nhap_lan_2
                    if final_value != '':
                        final_score_value = _parse_score(final_value)
                        if final_score_value is None:
                            return redirect(f'/nhap-diem-ket-thuc-theo-phach/?tui_phach={selected_bag.ma_tui_phach}&score_error=invalid')
                        entry.diem_cuoi_cung = final_score_value
                    if entry.diem_cuoi_cung is not None:
                        diem_thi.diem = entry.diem_cuoi_cung
                        diem_thi.save(update_fields=['diem'])
                entry.save()

            if not is_teacher:
                _, _, _, now_final_locked = _final_exam_phach_bag_status(selected_bag)
                if now_final_locked:
                    MaPhach.objects.filter(tui_phach=selected_bag).update(trang_thai='Đã hồi phách')
                    selected_bag.trang_thai_tui = 'Đã hồi phách'
                    selected_bag.save(update_fields=['trang_thai_tui'])
            return redirect(f'/nhap-diem-ket-thuc-theo-phach/?tui_phach={selected_bag.ma_tui_phach}&saved=1')

        entries = {
            item.ma_phach_id: item
            for item in NhapDiemCuoiKy.objects.filter(ma_phach__tui_phach=selected_bag).select_related('ma_phach')
        } if final_column else {}
        lan2_started = any(entry.nhap_lan_2 is not None for entry in entries.values())
        for index, ma_phach in enumerate(ma_phach_qs, start=1):
            entry = entries.get(ma_phach.ma_phach)
            lan1 = entry.nhap_lan_1 if entry and entry.nhap_lan_1 is not None else ''
            lan2 = entry.nhap_lan_2 if entry and entry.nhap_lan_2 is not None else ''
            difference = ''
            final_score = entry.diem_cuoi_cung if entry and entry.diem_cuoi_cung is not None else ''
            if lan1 != '' and lan2 != '':
                difference = abs(lan1 - lan2)
            phach_rows.append({
                'stt': index,
                'ma_phach': ma_phach,
                'lan1': lan1,
                'lan2': lan2,
                'difference': difference,
                'final_score': final_score,
                'needs_final': difference != '' and difference != 0 and not final_locked,
            })

    return render(request, 'HTKT/final_score_by_phach_entry.html', _base_context(request,
        is_teacher=is_teacher,
        bag_rows=candidate_bags,
        selected_bag=selected_bag,
        selected_hoc_phan=selected_hoc_phan,
        phach_rows=phach_rows,
        final_locked=final_locked,
        input_locked=input_locked,
        lan2_started=lan2_started,
        saved=saved,
        score_error=score_error,
        filters={'tui_phach': selected_bag_id, 'q': keyword},
        active_nav='final_score',
    ))
