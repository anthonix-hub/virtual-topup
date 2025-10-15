from rest_framework import serializers
# from topup_app.models import CustomUser
from topup_app.models import *
from rest_framework_simplejwt.tokens import RefreshToken

import random
import requests
from rest_framework import status
from rest_framework.response import Response
from rest_auth.registration.serializers import RegisterSerializer
from django.contrib.auth.password_validation import validate_password
from django.views.decorators.csrf import csrf_exempt

from allauth.account.adapter import get_adapter
from allauth.account.utils import setup_user_email
from allauth.account import app_settings as allauth_settings
from allauth.utils import (email_address_exists,
                               get_username_max_length)

# from django.core.exceptions import ObjectDoesNotExist
from rest_framework.validators import ValidationError

from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes

from rest_auth.models import TokenModel
from rest_auth.utils import import_callable
from rest_auth.serializers import UserDetailsSerializer as DefaultUserDetailsSerializer
from django.conf import settings

# This is to allow you to override the UserDetailsSerializer at any time.
# If you're sure you won't, you can skip this and use DefaultUserDetailsSerializer directly
rest_auth_serializers = getattr(settings, 'REST_AUTH_SERIALIZERS', {})
UserDetailsSerializer = import_callable(
    rest_auth_serializers.get('USER_DETAILS_SERIALIZER', DefaultUserDetailsSerializer)
)

# user Registration section  
class UserSerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=get_username_max_length(),min_length=allauth_settings.USERNAME_MIN_LENGTH,required=allauth_settings.USERNAME_REQUIRED
    )
    email = serializers.EmailField()    
    password = serializers.CharField(write_only=True)
    Fullname = serializers.CharField(max_length=50, )
    phone_number = serializers.CharField(max_length=15,)
    Address = serializers.CharField(max_length=200, )
    # Account_reference = serializers.CharField(max_length=36)
    referer_code = serializers.CharField(max_length=36, required=False, allow_blank=True, allow_null=True,)
    bvn = serializers.CharField(max_length=11)

    def validate_username(self, username):
        username = get_adapter().clean_username(username)
        return username

    def validate_email(self, email):
        email = get_adapter().clean_email(email)
        if allauth_settings.UNIQUE_EMAIL:
            if email and email_address_exists(email):
                raise serializers.ValidationError(("A user is already registered with this e-mail address."))
        return email

    def validate_password1(self, password):
        return get_adapter().clean_password(password)

    def custom_signup(self, request, user):
        # we can define our custom signup logic here
        # For example, we can assign additional attributes to the user object
        # or perform other custom operations during the signup process.
        pass

    def get_cleaned_data(self):
        return {
            'username': self.validated_data.get('username', ''),
            'password1': self.validated_data.get('password', ''),
            'email': self.validated_data.get('email', '')

        }
        
   
    # Save method
    @csrf_exempt
    def save(self, request):
        # Get adapter and create a new user
        adapter = get_adapter()
        user = adapter.new_user(request)
        self.cleaned_data = self.get_cleaned_data()

        # Save additional fields to the user object
        user.phone_number = self.validated_data.get('phone_number')
        user.Fullname = self.validated_data.get('Fullname')
        user.Address = self.validated_data.get('Address')
        user.Account_reference = self.validated_data.get('username')
        
        # Get the refer_code from the serializer data
        referer_code = self.validated_data.get('referer_code')
        
        # Check if the referer_code exists in CustomUser
        try:
            user_instance = CustomUser.objects.get(username=referer_code)
        except CustomUser.DoesNotExist:
            # Handle the case where referer_code does not exist
            user_instance = None
        
        # Save the user using the adapter
        adapter.save_user(request, user, self)
        self.custom_signup(request, user)
        setup_user_email(request, user, []) 
    
        if user_instance:
            # Update user_referal table if user_instance exists
            user_referal.objects.filter(Account_reference=user.Account_reference).update(recommended_by=user_instance)
    
    
        # user_instance = CustomUser.objects.get(username=referer_code)

        # # Save the user using the adapter
        # adapter.save_user(request, user, self)
        # self.custom_signup(request, user)
        # setup_user_email(request, user, [])

        # Filters user_referal table using on Account_reference and update the recommended_by field
        # recom_profiles = user_referal.objects.filter(Account_reference=user.Account_reference).update(recommended_by=user_instance)
        
        # Make API request to create virtual account
        url = "https://api.lenco.ng/access/v1/virtual-accounts"
        
        payload = {
            "isStatic": True,
            "createNewAccount": True,
            "accountName": self.validated_data.get('Fullname'),
            "transactionReference": self.validated_data.get('username'),
            "bvn": self.validated_data.get('bvn')
            # "bvn": str(random.randint(10000000000, 99999999999))[:11]
        }
        
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "Authorization": "Bearer 09e596605df91f77f4ce86ab4b57fc5bc9f309019df03f16afa4dcf80bd11fbe"
        }
        
        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == status.HTTP_200_OK:
            response_data = response.json()
            bank_account = response_data['data']['bankAccount']
            acc_number = bank_account['accountNumber']
            acc_name = bank_account['accountName']
            bank_name = bank_account['bank']['name']
            transactRef = response_data['data']['meta']['transactionReference']
            AccountRef = response_data['data']['accountReference']

            # Create a virtual account object
            virtual_account = virtualAcc.objects.create(
                AccName=acc_name,
                AccNumber=acc_number,
                bankName=bank_name,
                transactionReference=transactRef,
                AccountReference=AccountRef
            )

            # Create a dictionary with the virtual account details
            virtual_account_details = {
                'AccName': acc_name,
                'AccNumber': acc_number,
                'bankName': bank_name,
                'transactionReference': transactRef,
                'AccountReference': AccountRef
            }

            # Send email with confirmation link
            # token = default_token_generator.make_token(user)
            # uid = urlsafe_base64_encode(force_bytes(user.pk))
            # confirmation_url = f"http://yourdomain.com/email-confirmation/{uid}/{token}/"
            
            # subject = 'Confirm Your Email'
            # message = render_to_string('topup_app/confirmation_email.html', {
            #     'user': user,
            #     'confirmation_url': confirmation_url,
            # })
            # user.email_user(subject, message)
          
            return user
        else:
            # Raise a validation error if the API request fails
            raise serializers.ValidationError(response.json())
 
class profileSerializer(serializers.ModelSerializer):
    class Meta:
        model= virtualAcc
        fields = '__all__'
        
        
# **************DataPurchase Serializer section ******************
class DataPurchaseSerializer(serializers.Serializer):
    network_id = serializers.IntegerField()
    mobile_number = serializers.CharField(max_length=15)
    plan_id = serializers.CharField(max_length=15)
    transactionReference = serializers.CharField(max_length=36)

    class Meta:
        model= Datapurchase
        fields = (
            'network_id',
            'mobile_number',
            'plan_id',
            'transactionReference',
        )
        
    
    def create(self, validated_data):
        # You can perform any additional processing or business logic here
        return validated_data
        
# **************Login Serializer section ******************
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
# **************DataPurchase Serializer section ******************
class Airtime_topupSerializer(serializers.Serializer):
    network_id = serializers.IntegerField()
    mobile_number = serializers.CharField(max_length=15)
    plan_id = serializers.CharField(max_length=15)
    transactionReference = serializers.CharField(max_length=36)

    class Meta:
        model= Datapurchase
        fields = (
            'network_id',
            'amount',
            'mobile_number',
            'transactionReference',
        )
        
    
    def create(self, validated_data):
        # You can perform any additional processing or business logic here
        return validated_data
    
# **************Utility_billPurchase Serializer section ******************
class Utility_BillSerializer(serializers.Serializer):
    disco = serializers.CharField(max_length=15)
    amount = serializers.IntegerField()
    meter_number = serializers.CharField(max_length=15)
    MeterType = serializers.IntegerField()
    transactionReference = serializers.CharField(max_length=36)

    # disco = serializer_data.get('disco')

    class Meta:
        model= UtilityBillPayment
        fields = (
            'disco',
            'amount',
            'meter_number',
            'MeterType',
            'transactionReference',
        )
        # MeterType(PREPAID:1,POSTPAID:2)
    
    def create(self, validated_data):
        return validated_data

class Data_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= Data_plan_variable
        fields = '__all__'
        

class MTN_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= MTN
        fields = '__all__'
        

class Glo_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= Glo
        fields = '__all__'
        

class Airtel_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= Airtel
        fields = '__all__'
        

class nineMobile_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= nineMobile
        fields = '__all__'
        
# class TelecomPlanSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = TelecomPlan
#         fields = '__all__'        
        

class Cable_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= CableSubPriceVariable
        fields = '__all__'

class GOTV_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= GOTVPLAN
        fields = '__all__'
        
class DSTV_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= DSTVPLAN
        fields = '__all__'
        
class STARTIME_priceSerializer(serializers.ModelSerializer):
    class Meta:
        model= STARTIMEPLAN
        fields = '__all__'
        
class Cable_Serializer(serializers.ModelSerializer):
    class Meta:
        model= CableSubing
        fields = '__all__'
        
class Electric_Serializer(serializers.ModelSerializer):
    class Meta:
        model= UtilityBillPayment
        fields = '__all__'
        
class Airtime_Serializer(serializers.ModelSerializer):
    class Meta:
        model= Airtime_topup
        fields = '__all__'
        
class Data_Serializer(serializers.ModelSerializer):
    class Meta:
        model= Datapurchase
        fields = '__all__'
        
class ReferralSerializer(serializers.ModelSerializer):
    class Meta:
        model= user_referal
        fields = (
            "code",
            "numbers_refered",
            "Referal_bonus",
            "payment_status",
            "requested_bonus", 
            "total_withdrawed_bonus"
            )

class RequestReferralBonusSerializer(serializers.Serializer):
    transactionReference = serializers.CharField(max_length=36)
    accountNumber = serializers.CharField(max_length=36,required=False, allow_blank=True, allow_null=True,)
    Bank = serializers.CharField(max_length=36,required=False, allow_blank=True, allow_null=True,)
    payment_mode_requested = serializers.ChoiceField(choices=['bank_account', 'swift_account'])

class ChangePasswordSerializer(serializers.Serializer):
    model = CustomUser
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    account_reference = serializers.CharField(required=True)

class DeleteAccountSerializer(serializers.Serializer):
    model = CustomUser
    password = serializers.CharField(required=True)
    account_reference = serializers.CharField(required=True)

class CustomTokenSerializer(serializers.Serializer):
    token = serializers.CharField()
    
    
    
    

