from django.shortcuts import render, redirect
from datetime import datetime, timedelta
import random

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

# ---------------------------------------------------
# 전역 캐시: 회차(20개) + 내가 산 로또 티켓들
# ---------------------------------------------------
ROUNDS_CACHE = None
BUY_LIST = []  # [{ "user": "username", "round": 21, "numbers": [...], "type": "자동" }, ...]


# -------------------------------
# 번호 생성 함수
# -------------------------------
def generate_numbers():
    nums = sorted(random.sample(range(1, 46), 6))
    bonus = random.choice([n for n in range(1, 46) if n not in nums])
    return nums, bonus


# -------------------------------
# 회차 20개 생성 (20회차 ~ 1회차)
# -------------------------------
def generate_rounds():
    today = datetime.now()

    # 이번 주 토요일 계산
    weekday = today.weekday()          # 0=월, ..., 5=토, 6=일
    days_until_sat = (5 - weekday) % 7
    this_week_sat = today + timedelta(days=days_until_sat)

    latest_round = 20
    rounds = []

    for i in range(20):
        round_no = latest_round - i
        draw_date = this_week_sat - timedelta(weeks=i)

        nums, bonus = generate_numbers()

        rounds.append({
            "round": round_no,
            "date": draw_date.strftime("%Y년 %m월 %d일"),
            "numbers": nums,
            "bonus": bonus,
        })

    return rounds


# -------------------------------
# 회차 목록 캐시 가져오기 (서버 켜져있는 동안 고정)
# -------------------------------
def get_rounds():
    global ROUNDS_CACHE
    if ROUNDS_CACHE is None:
        ROUNDS_CACHE = generate_rounds()
    return ROUNDS_CACHE


# -------------------------------
# 홈 화면
# -------------------------------
def home(request):
    rounds = get_rounds()
    latest = rounds[0]   # 20회차
    return render(request, "lotto/home.html", {"latest": latest})


# -------------------------------
# 회차 목록 화면
# -------------------------------
def round_list(request):
    rounds = get_rounds()
    return render(request, "lotto/round_list.html", {"rounds": rounds})


# -------------------------------
# 회원가입
# -------------------------------
def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # 회원가입 후 자동 로그인
            login(request, user)
            return redirect("lotto:home")
    else:
        form = UserCreationForm()
    return render(request, "lotto/signup.html", {"form": form})


# -------------------------------
# 로또 구매 (로그인 필수)
# -------------------------------
@login_required
def buy(request):
    rounds = get_rounds()
    latest_round = rounds[0]["round"]      # 20회차
    purchase_round = latest_round + 1      # 21회차

    global BUY_LIST

    # ⭐ 자동 구매
    if request.method == "POST" and "auto" in request.POST:
        numbers = sorted(random.sample(range(1, 46), 6))
        BUY_LIST.append({
            "user": request.user.username,
            "round": purchase_round,
            "numbers": numbers,
            "type": "자동",
        })
        return redirect("lotto:buy")

    # ⭐ 수동 구매
    if request.method == "POST" and "manual" in request.POST:
        try:
            nums = [
                int(request.POST.get("n1")),
                int(request.POST.get("n2")),
                int(request.POST.get("n3")),
                int(request.POST.get("n4")),
                int(request.POST.get("n5")),
                int(request.POST.get("n6")),
            ]
        except (TypeError, ValueError):
            # 입력이 잘못됐을 경우 그냥 다시 페이지 렌더링
            return redirect("lotto:buy")

        nums = sorted(nums)

        BUY_LIST.append({
            "user": request.user.username,
            "round": purchase_round,
            "numbers": nums,
            "type": "수동",
        })
        return redirect("lotto:buy")

    # 현재 로그인한 사용자 티켓만 보여주기
    user_tickets = [
        t for t in BUY_LIST if t.get("user") == request.user.username
    ]

    return render(request, "lotto/buy.html", {
        "buy_list": user_tickets,
        "purchase_round": purchase_round,
    })


# -------------------------------
# 내 티켓 (로그인 필수)
# -------------------------------
@login_required
def my_tickets(request):
    # 현재 로그인한 사용자 티켓만 필터링
    user_tickets = []
    for idx, t in enumerate(BUY_LIST):
        if t.get("user") == request.user.username:
            user_tickets.append({
                "index": idx,           # 삭제할 때 사용할 인덱스
                "round": t["round"],
                "numbers": t["numbers"],
                "type": t["type"],
            })

    return render(request, "lotto/my_tickets.html", {"tickets": user_tickets})


# -------------------------------
# 티켓 삭제 (로그인 필수)
# -------------------------------
@login_required
def delete_ticket(request, idx):
    global BUY_LIST
    if 0 <= idx < len(BUY_LIST):
        # 본인 티켓만 삭제 가능하도록 체크
        if BUY_LIST[idx].get("user") == request.user.username:
            del BUY_LIST[idx]
    return redirect("lotto:my_tickets")
