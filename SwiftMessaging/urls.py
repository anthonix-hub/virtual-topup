from django.urls import path
from . import views
from django.conf import settings
from topup_app.views import *
 
urlpatterns = [
    path('email_sending', views.email_sending, name='email_sending'),
    
]