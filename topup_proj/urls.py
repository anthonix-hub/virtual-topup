from django.contrib import admin
from django.urls import path,include
from django.conf.urls import url
from allauth.account.views import confirm_email
from topup_app import views as acc_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('topup_app.urls')),
    path('SwiftMessaging', include('SwiftMessaging.urls')),
    url(r'^user/', include('rest_auth.urls')),
    url(r'^user/registration/', include('rest_auth.registration.urls')),
    url(r'^account/', include('allauth.urls')),
    url(r'^accounts-rest/registration/account-confirm-email/(?P<key>.+)/$', confirm_email, name='account_confirm_email'),
    
    # url to perform Forget password operation
    path('user/forgot-password/', include('django_rest_passwordreset.urls', namespace='password_reset')),
    path('user/forgot-password/confirm/', include('django_rest_passwordreset.urls', namespace='password_reset')),
    path('user/forgot-password/validate-token/', acc_views.CustomPasswordTokenVerificationView.as_view(), name='password_reset_verify_token'), #this validates the token inputed by the user
    
    # Password reset/change
    path('reset-password/request/', include('django_rest_passwordreset.urls', namespace='password_reset')),
    
    
]
