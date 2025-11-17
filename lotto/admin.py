from django.contrib import admin
from .models import Draw, Ticket

@admin.register(Draw)
class DrawAdmin(admin.ModelAdmin):
    list_display = ('round', 'date', 'n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'bonus')

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'round', 'type', 'bought_at')
    list_filter = ('round', 'type', 'user')
    search_fields = ('user__username',)

from django.urls import path
from django.shortcuts import render
from django.db.models import Count
from django.contrib.auth.decorators import user_passes_test

def stats_view(request):

    # 전체 판매량
    total_sold = Ticket.objects.count()

    # 회차별 판매량
    round_sales = (
        Ticket.objects.values('round')
        .annotate(count=Count('id'))
        .order_by('-round')
    )

    # 회차별 당첨자 수 계산
    draw_results = []
    draws = Draw.objects.all()

    for draw in draws:
        tickets = Ticket.objects.filter(round=draw.round)

        # 등수별 당첨자 계산
        first = second = third = fourth = fifth = 0

        for t in tickets:
            match = len(set(t.numbers()) & set(draw.numbers()))
            bonus_match = draw.bonus in t.numbers()

            if match == 6:
                first += 1
            elif match == 5 and bonus_match:
                second += 1
            elif match == 5:
                third += 1
            elif match == 4:
                fourth += 1
            elif match == 3:
                fifth += 1

        draw_results.append({
            "round": draw.round,
            "date": draw.date,
            "sales": tickets.count(),
            "1등": first,
            "2등": second,
            "3등": third,
            "4등": fourth,
            "5등": fifth,
        })

    context = {
        "total_sold": total_sold,
        "round_sales": round_sales,
        "draw_results": draw_results,
    }

    return render(request, "lotto/admin_stats.html", context)


# 관리자 URL 등록
def get_admin_urls(urls):
    def get_urls():
        my_urls = [
            path("lotto-stats/", admin.site.admin_view(stats_view), name="lotto_stats"),
        ]
        return my_urls + urls
    return get_urls

admin.site.get_urls = get_admin_urls(admin.site.get_urls())


##수정전


