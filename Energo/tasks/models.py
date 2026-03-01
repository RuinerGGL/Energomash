from django.db import models
from django.contrib.auth.models import User

class Group(models.Model):
    GROUP_CHOICES = [
        ('ANALYST', 'Аналитик'),
        ('DEVELOPER', 'Разработчик'),
        ('TESTER', 'Тестировщик'),
    ]
    name = models.CharField(max_length=50, choices=GROUP_CHOICES, unique=True)
    
    def __str__(self):
        return self.get_name_display()
    
    class Meta:
        verbose_name = 'Группа'
        verbose_name_plural = 'Группы'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.group}"
    
    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

class Task(models.Model):
    STATUS_CHOICES = [
        ('NEW', 'Новая'),
        ('IN_PROGRESS', 'В работе'),
        ('COMPLETED', 'Завершена'),
    ]
    PRIORITY_CHOICES = [
        ('LOW', 'Низкий'),
        ('MEDIUM', 'Средний'),
        ('HIGH', 'Высокий'),
    ]
    
    title = models.CharField('Заголовок', max_length=200)
    description = models.TextField('Описание')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='NEW')
    priority = models.CharField('Приоритет', max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_tasks')
    executor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True)
    
    def __str__(self):
        return f"{self.id}. {self.title}"
    
    class Meta:
        ordering = ['-created_at']