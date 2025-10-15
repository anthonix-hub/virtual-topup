from django.urls import path
from . import views
from django.conf import settings
from .views import CustomPasswordChangeView, CustomPasswordChangeDoneView
from .views import CustomConfirmEmailView
from rest_framework.routers import DefaultRouter
from topup_app.views import *
from rest_framework import routers

from django.contrib.auth.views import(
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView
)
 
urlpatterns = [
    path('user_referalView/<str:Account_reference>/', user_referalView.as_view(), name='user_referalView'),
    path('request_RefBonus/', views.RequestBonusView, name='request_RefBonus'),
    path('profile/<str:transactionReference>/', profiledetails.as_view(), name='profiledetails'),
    path('TransactHistory/<str:transactionReference>/', TransactionHistory.as_view(), name='TransactHistory'),
    path('DataHistory/<str:transactionReference>/', DataHistory.as_view(), name='DataHistory'),
    path('AirtimeHistory/<str:transactionReference>/', AirtimeHistory.as_view(), name='AirtimeHistory'),
    path('CableHistory/<str:transactionReference>/', CableHistory.as_view(), name='CableHistory'),
    path('Electric_billHistory/<str:transactionReference>/', Electric_billHistory.as_view(), name='Electric_billHistory'),
    path('data_purchase/', views.data_purchase, name='data_purchase'),
    path('airtime_topup/', views.airtime_topup, name='airtime_topup'),
    path('cablesub/', views.cablesub, name='cablesub'),
    path('Utility_bill/', views.Utility_bill, name='Utility_bill'),
    path('dataprice_old/', DataPriceItems.as_view(), name='dataprice_old'),
    path('dataprice/', CombinedDataPriceList.as_view(), name='dataprice'),
    path('cableprice/', CombinedCabelPriceList.as_view(), name='cableprice'),
    # path('dataPriceList/', AllTelecomPlansAPIView.as_view(), name='dataPriceList'),
    # path('cableprice/', CablePriceItems.as_view(), name='cableprice'),    
    path('webhooklistener', webhooklistener),
    path('', views.index, name='index'),
    
    path('user/login/', AuthToken.as_view(), name="login"),
    path('user/logout/', LogoutAPIView.as_view(), name='logout'),
    path('accounts/login/', views.confirmedpage, name='confirmedpage'),
 
    path('user/change-password/', views.ChangePasswordView, name='change-password'),
    path('user/account_deletion/', views.AccountDeletion, name='Account_deletion'), #Soft Delete endpoint
 
    path('accounts/verify-email/<str:key>/', CustomConfirmEmailView.as_view(), name='account_confirm_email'),
    

    
]



