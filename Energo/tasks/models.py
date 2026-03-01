from django.db import models
from django.contrib.auth.models import User

class Group(models.Model):
    GROUP_CHOICES = [
        ('LAWYER', 'Юрист'),
        ('ACCOUNTANT', 'Бухгалтер'),
        ('MANAGER', 'Менеджер'),
        ('DIRECTOR', 'Директор'),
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

class Contract(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Черновик'),
        ('ACTIVE', 'Действует'),
        ('EXPIRED', 'Истек'),
        ('TERMINATED', 'Расторгнут'),
    ]
    
    contract_number = models.CharField('Номер договора', max_length=50, unique=True)
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True)
    date_signed = models.DateField('Дата подписания')
    date_start = models.DateField('Дата начала')
    date_end = models.DateField('Дата окончания')
    amount = models.DecimalField('Сумма', max_digits=15, decimal_places=2, null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    
    contractor_name = models.CharField('Контрагент', max_length=200)
    contractor_inn = models.CharField('ИНН контрагента', max_length=12, blank=True)
    
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_contracts')
    executor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_contracts')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True)
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    def __str__(self):
        return f"{self.contract_number} - {self.title}"
    
    class Meta:
        verbose_name = 'Договор'
        verbose_name_plural = 'Договоры'
        ordering = ['-created_at']