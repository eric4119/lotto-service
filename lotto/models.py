from django.db import models
from django.contrib.auth.models import User

class Draw(models.Model):
    round = models.IntegerField(unique=True)
    n1 = models.IntegerField()
    n2 = models.IntegerField()
    n3 = models.IntegerField()
    n4 = models.IntegerField()
    n5 = models.IntegerField()
    n6 = models.IntegerField()
    bonus = models.IntegerField()
    date = models.DateField()

    def numbers(self):
        return [self.n1, self.n2, self.n3, self.n4, self.n5, self.n6]

    def __str__(self):
        return f"{self.round}회차"

class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    round = models.IntegerField()
    n1 = models.IntegerField()
    n2 = models.IntegerField()
    n3 = models.IntegerField()
    n4 = models.IntegerField()
    n5 = models.IntegerField()
    n6 = models.IntegerField()
    type = models.CharField(max_length=10)  # 자동 / 수동
    bought_at = models.DateTimeField(auto_now_add=True)

    def numbers(self):
        return [self.n1, self.n2, self.n3, self.n4, self.n5, self.n6]

    def __str__(self):
        return f"{self.user.username} - {self.round}회차"
