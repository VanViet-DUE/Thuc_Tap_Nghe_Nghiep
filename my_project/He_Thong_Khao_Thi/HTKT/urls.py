from django.urls import path

from . import views

urlpatterns = [
    path('', views.login_view, name='login_home'),
    path('dang-nhap/', views.login_view, name='login'),
    path('dang-xuat/', views.logout_view, name='logout'),
    path('cau-hinh/thoi-gian-nhap-diem-thanh-phan/', views.component_score_time_config, name='component_score_time_config'),
    path('cau-hinh/cot-diem-trong-so/', views.grade_column_weight_config, name='grade_column_weight_config'),
    path('cau-hinh/muc-xu-phat-vi-pham/', views.violation_penalty_config, name='violation_penalty_config'),
    path('nhap-diem-thanh-phan/', views.component_score_entry, name='component_score_entry'),
    path('nhap-diem-thanh-phan/tai-mau-excel/', views.component_score_template_download, name='component_score_template_download'),
    path('nhap-diem-thanh-phan/nhap-excel/', views.component_score_excel_upload, name='component_score_excel_upload'),
    path('nhap-diem-ket-thuc/', views.final_score_entry, name='final_score_entry'),
    path('nhap-diem-ket-thuc-theo-phach/', views.final_score_by_phach_entry, name='final_score_by_phach_entry'),
    path('sinh-vien-vang-thi/', views.absent_student_list, name='absent_student_list'),
    path('sinh-vien-vang-thi/<str:ma_du_thi>/chuyen-ca/', views.absent_student_transfer, name='absent_student_transfer'),
    path('sinh-vien-vang-thi/<str:ma_du_thi>/', views.absent_student_detail, name='absent_student_detail'),
    path('ca-thi/', views.exam_session_list, name='exam_session_list'),
    path('ca-thi/<str:ma_ca_thi>/', views.exam_session_detail, name='exam_session_detail'),
    path('diem-danh-can-bo-coi-thi/', views.exam_staff_attendance, name='exam_staff_attendance'),
]
