from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = "lotto"

urlpatterns = [
    path('', views.home, name='home'),                          # 홈 화면
    path('rounds/', views.round_list, name='round_list'),       # 회차 목록
    path('buy/', views.buy, name='buy'),                        # 로또 구매
    path('my-tickets/', views.my_tickets, name='my_tickets'),   # 내 티켓
    path('delete/<int:idx>/', views.delete_ticket, name='delete_ticket'),  # 티켓 삭제

    # ⭐ 회원가입 / 로그인 / 로그아웃
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(
        template_name='lotto/login.html'
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
