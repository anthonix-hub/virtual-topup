from django.shortcuts import render,redirect
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.db.models.expressions import F

from allauth.account.views import PasswordResetView
from allauth.account.views import ConfirmEmailView
from allauth.account.models import EmailAddress
from topup_app.models import *
from topup_app.serializers import *
  
# from .permissions import IsSuperuserOrIsSelf

from rest_framework import viewsets, mixins, status
from rest_framework.request import Request
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
# from rest_framework_simplejwt.serializers import TokvalidtenObtainPairSerializer
from rest_framework.response import Response
from rest_framework import status, generics, viewsets, parsers, renderers, permissions
from rest_framework.decorators import api_view, permission_classes, action

from django.views.generic import TemplateView
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy
from django.http import Http404
from django.utils.http import urlsafe_base64_decode
from django.core.mail import send_mail, EmailMultiAlternatives
 
from django.contrib.auth.views import PasswordChangeDoneView
from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from django.contrib.auth.views import PasswordResetConfirmView
from django.contrib.auth.models import update_last_login

from django.dispatch import receiver
from django.template.loader import render_to_string
# from vuedj.constants import site_url, site_full_name, site_shortcut_name

from django_rest_passwordreset.models import ResetPasswordToken
from django_rest_passwordreset.views import get_password_reset_token_expiry_time
from django_rest_passwordreset.signals import reset_password_token_created

from django.utils import timezone
from datetime import timedelta

import requests 
import json
import logging
import os
import ast

from smtplib import SMTPAuthenticationError, SMTPException
from topup_proj import settings
import jwt
import datetime

# referer table reset
def referal_scheduler():
    referal_bonus_reset = user_referal.objects.all().filter(payment_status='paid')
    referal_bonus_reset.update(Referal_bonus=F('Referal_bonus')-1000, numbers_refered=F('numbers_refered')-10, payment_status='NONE', request_bonus=False, requested_bonus=0)
 
def Referal_withdrawal_alert(user, amount_requested, payment_mode_requested, referred_users_count):
    subject = f'Withdrawal of referral bonus requested by {user}'
    message = f'''
        <html>
            <head>Bonus Withdrawal Request</head>
            <body class="">
                <h3>Admin, <strong>{user}</strong> has requested to withdraw referral bonus of <strong>#{amount_requested}</strong>
                    through {payment_mode_requested}.<br>
                    {user} has referred <strong>{referred_users_count}</strong> users.
                </h3>
            </body>
        </html>
    '''
    sender_email = 'support@swiftaccess.online'
    recipient_email = 'swiftaccess247@gmail.com'

    try:
        send_mail(
            subject,
            '',
            sender_email,
            [recipient_email],
            html_message=message,  # Specify the HTML message
            fail_silently=False
        )
        print('Email sent successfully')
    except ConnectionError:
        print('Connection error: Unable to connect to the email server')
    except SMTPAuthenticationError:
        print('Authentication error: Email server authentication failed')
    except SMTPException as e:
        print(f'Email sending error: {e}')
    except Exception as e:
        print(f'An unexpected error occurred: {e}')
        
        
@csrf_exempt
@api_view(['POST'])
def RequestBonusView(request):
    # *******************  referral bonus request ******************
    serializer_data = request.data
    transactionReference = serializer_data.get('transactionReference')      
    payment_mode_requested = serializer_data.get('payment_mode_requested')
    accountNumber = serializer_data.get('accountNumber')
    send_to_Bank = serializer_data.get('Bank')
    
    referal_user = user_referal.objects.get(Account_reference=transactionReference)
    virtual_acc = virtualAcc.objects.get(transactionReference=transactionReference)
    if referal_user.numbers_refered >= 10:
        if serializer_data.get('payment_mode_requested') == "bank_account":
            referal_user.request_bonus = True
            referal_user.requested_bonus = referal_user.Referal_bonus
            referal_user.numbers_refered = 0
            referal_user.Referal_bonus = 0
            referal_user.payment_status = "pending"
            referal_user.payment_mode_requested = payment_mode_requested
            referal_user.accountNumber = accountNumber
            referal_user.Bank = send_to_Bank
            referal_user.save()
        
        elif serializer_data.get('payment_mode_requested') == "swift_account":
            # referal_user.request_bonus = True
            referal_user.payment_mode_requested = payment_mode_requested
            referal_user.numbers_refered = 0
            referal_user.requested_bonus = referal_user.Referal_bonus
            referal_user.Referal_bonus = 0
            referal_user.total_withdrawed_bonus += referal_user.requested_bonus
            referal_user.payment_status = 'paid'
            referal_user.save()
            
            added_bonus_to_mainAcc = virtual_acc.AccBalance
            added_bonus_to_mainAcc = int(added_bonus_to_mainAcc) + int(referal_user.requested_bonus)
            virtual_acc.AccBalance = added_bonus_to_mainAcc
            virtual_acc.save()
        else:
            pass
        # 
        # referal_record = ReferalPaymentRecord.objects.all().get(transactionReference=transactionReference)
        
        # request_mark = user_referal.objects.all().filter(numbers_refered__gte=3).filter(user=request.user)
        # request_mark.update(request_bonus=True, requested_bonus=recomms_rewards,total_withdrawed_bonus=F('total_withdrawed_bonus')+recomms_rewards)
        # request_mark.update(request_bonus=True, requested_bonus=10000,total_withdrawed_bonus=F('total_withdrawed_bonus')+10000)
    
        # request_marked = user_referal.objects.all().filter(recommended_by = request.user)
        # request_marked.update(recommended_by= None)
    
        # ****** mailing Admin ****
        user = referal_user.Account_reference
        amount_requested = referal_user.Referal_bonus  # Replace with the actual field name
        referred_users_count = referal_user.numbers_refered  # Replace with the actual field name
        # Referal_withdrawal_alert(user, amount_requested, payment_mode_requested, referred_users_count)
    
        return Response(status=200)
    else:
        return Response(status=400)
        
        # / .****** mailing Admin *****
    # ******************* / .referral bonus request ****************
 
logger = logging.getLogger(__name__)

# Redirected page after user confirms email
class CustomConfirmEmailView(ConfirmEmailView):

    def get(self, *args, **kwargs):
        # Call the parent get method to handle email confirmation
        response = super().get(*args, **kwargs)

        # Perform custom redirection after email confirmation
        if response.status_code == 302:  # Check if a redirection is happening
            return redirect('topup_app/verification_success.html')  # Replace with your desired URL

        return response

# ****** Password change view
class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'topup_app/custom_password_change.html'
    success_url = reverse_lazy('password_change_done')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Your password has been changed successfully.')
        return response

    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        return self.render_to_response(self.get_context_data(form=form))

class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = 'topup_app/custom_password_change_done.html'  # Your custom template for password change done

def confirmedpage(request):
    context={}
    return render(request, "topup_app/email_confirmed_page.html", context)

class profiledetails(generics.RetrieveAPIView):
    queryset = virtualAcc.objects.all()
    serializer_class = profileSerializer
    lookup_field = 'transactionReference'
    
class AirtimeHistory(generics.ListAPIView):
    serializer_class = Airtime_Serializer
    lookup_field = 'transactionReference'

    def get_queryset(self):
        transaction_reference = self.kwargs[self.lookup_field]
        queryset = Airtime_topup.objects.filter(transactionReference=transaction_reference)
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
class DataHistory(generics.ListAPIView):
    serializer_class = Data_Serializer
    lookup_field = 'transactionReference'

    def get_queryset(self):
        transaction_reference = self.kwargs[self.lookup_field]
        queryset = Datapurchase.objects.filter(transactionReference=transaction_reference)
        return queryset
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
class CableHistory(generics.ListAPIView):
    serializer_class = Cable_Serializer
    lookup_field = 'transactionReference'

    def get_queryset(self):
        transaction_reference = self.kwargs[self.lookup_field]
        queryset = CableSubing.objects.filter(transactionReference=transaction_reference)
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
class Electric_billHistory(generics.ListAPIView):
    serializer_class = Electric_Serializer
    lookup_field = 'transactionReference'

    def get_queryset(self):
        transaction_reference = self.kwargs[self.lookup_field]
        queryset = UtilityBillPayment.objects.filter(transactionReference=transaction_reference)
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        # if not queryset.exists():
        #     raise NotFound("No CableSubing matches the given transactionReference.")
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
# View for the data_sub price display API 
class DataPriceItems(generics.ListAPIView):
    queryset = Data_plan_variable.objects.all()
    serializer_class = Data_priceSerializer
        
# View for the data_sub price display API 
class CombinedDataPriceList(APIView):
    def get(self, request, *args, **kwargs):
        MTN_price = MTN.objects.all()
        Glo_price = Glo.objects.all()
        Airtel_price = Airtel.objects.all()
        _9Mobile_price = nineMobile.objects.all()

        MTN_serializer = MTN_priceSerializer(MTN_price, many=True)
        Glo_serializer = Glo_priceSerializer(Glo_price, many=True)
        Airtel_serializer = Airtel_priceSerializer(Airtel_price, many=True)
        _9Mobile_serializer = nineMobile_priceSerializer(_9Mobile_price, many=True)

        combined_data = {
            'MTN': MTN_serializer.data,
            'GLO': Glo_serializer.data,
            'Airtel': Airtel_serializer.data,
            '9Mobile': _9Mobile_serializer.data
        }

        return Response(combined_data)
    
# View for the cabel_sub price display API 
class CombinedCabelPriceList(APIView):
    def get(self, request, *args, **kwargs):
        GOTV_price = GOTVPLAN.objects.all()
        DSTV_price = DSTVPLAN.objects.all()
        STARTIME_price = STARTIMEPLAN.objects.all()

        GOTV_serializer = GOTV_priceSerializer(GOTV_price, many=True)
        DSTV_serializer = DSTV_priceSerializer(DSTV_price, many=True)
        STARTIME_serializer = STARTIME_priceSerializer(STARTIME_price, many=True)

        combined_data = {
            'GOTV': GOTV_serializer.data,
            'DSTV': DSTV_serializer.data,
            'STARTIME': STARTIME_serializer.data,
        }

        return Response(combined_data)

class TransactionHistory(generics.RetrieveAPIView):
    queryset = Datapurchase.objects.all()
    serializer_class = Data_Serializer
    lookup_field = 'transactionReference'

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        transaction_reference = instance.transactionReference
        
        datapurchase_details = Datapurchase.objects.filter(transactionReference=transaction_reference).first()
        cable_subing_details = CableSubing.objects.filter(transactionReference=transaction_reference).first()
        airtime_topup_details = Airtime_topup.objects.filter(transactionReference=transaction_reference).first()

        if not datapurchase_details or not cable_subing_details or not airtime_topup_details:
            return Response({'error': 'No record yet'}, status=status.HTTP_404_NOT_FOUND)

        datapurchase_serializer = Data_Serializer(datapurchase_details)
        cable_subing_serializer = Cable_Serializer(cable_subing_details)
        airtime_topup_serializer = Airtime_Serializer(airtime_topup_details)

        combined_data = {
            'datapurchase': datapurchase_serializer.data,
            'cable_subing': cable_subing_serializer.data,
            'airtime_topup': airtime_topup_serializer.data
        }

        return Response(combined_data)

# ******************************************************
class TransactionHistory(generics.RetrieveAPIView):
    datapurchase_serializer = Data_Serializer
    cable_subing_serializer = Cable_Serializer
    airtime_topup_serializer = Airtime_Serializer
    
    lookup_field = 'transactionReference'  # Use the appropriate field

    def get(self, request, *args, **kwargs):
        transaction_reference = self.kwargs[self.lookup_field]

        try:
            datapurchase_details = Datapurchase.objects.filter(transactionReference=transaction_reference)
            cable_subing_details = CableSubing.objects.filter(transactionReference=transaction_reference)
            airtime_topup_details = Airtime_topup.objects.filter(transactionReference=transaction_reference)
        except datapurchase_details.DoesNotExist:
            # Handle the case where ModelA instance doesn't exist
            pass
        except cable_subing_details.DoesNotExist:
            # Handle the case where ModelB instance doesn't exist
            pass
        except airtime_topup_details.DoesNotExist:
            # Handle the case where ModelB instance doesn't exist
            pass

        serializer_airtime = self.datapurchase_serializer(datapurchase_details)
        serializer_cable = self.cable_subing_serializer(cable_subing_details)
        serializer_Data = self.airtime_topup_serializer(airtime_topup_details)

        return Response({
            'AirtimeHistory': serializer_airtime.data,
            'CableHistory': serializer_cable.data,
            'DataHistory': serializer_Data.data
        })
        
# ******************************************************
    
# View for the cable_sub price display API 
class CablePriceItems(generics.ListAPIView):
    queryset = CableSubPriceVariable.objects.all()
    serializer_class = Cable_priceSerializer
    
# View for the referal display API 
class user_referalView(generics.RetrieveAPIView):
    queryset = user_referal.objects.all()
    serializer_class = ReferralSerializer
    lookup_field = 'Account_reference'

# Create a FileHandler and set its properties
file_handler = logging.FileHandler('logs.txt')
file_handler.setLevel(logging.DEBUG)

# Create a formatter and set it on the FileHandler
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# Add the FileHandler to the logger
logger.addHandler(file_handler)

def index(request):
    context={}
    return render(request, "topup_app/index.html", context)

# *********************This section handles the login process******************
class AuthToken(ObtainAuthToken):
    @staticmethod
    def create_token(user):
        user_token_payload = {
            "user_id": str(user.pk),
            "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=720),
            "iat": datetime.datetime.utcnow()
        }
        token = jwt.encode(user_token_payload, settings.SECRET_KEY, "HS256")
        return token

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token = AuthToken.create_token(user)
        
        update_last_login(None, user)
        
        profile = virtualAcc.objects.all().get(transactionReference=user.Account_reference)
        user_referal_details = user_referal.objects.all().get(user=user.pk)
        
        email_verified = EmailAddress.objects.filter(user=user, verified=True).exists()
        email_status = email_verified
        # referal_scheduler()#calling the Referer section to check referer payment status 
        
        variable_instance = system_Variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
        variable_instance.referer_bonus
        customUser=CustomUser.objects.all().get(Account_reference=user.Account_reference)
        
        
        # # *****************
        
        return Response({
            'token': token,
            'user_id': user.pk,
            'Fullname': user.Fullname,
            'username': user.username,
            'Account_reference': user.Account_reference,
            'phone_number': user.phone_number,
            'email': user.email,
            'email_verified': email_status, 
            'Account_balance': str(float(profile.AccBalance)),
            'Account_number': profile.AccNumber,
            'Account_name': profile.AccName,
            'BankName': profile.bankName,
            'referal_code': user_referal_details.code,
            'numbers_refered': user_referal_details.numbers_refered,
            'Referal_bonus': user_referal_details.Referal_bonus,
            'payment_status': user_referal_details.payment_status,
            'bonus_requested': user_referal_details.request_bonus,
            'amount_per_referer': variable_instance.referer_bonus,
            'last_login' : customUser.last_login,
            'date_joined' : customUser.date_joined,
        })
# ********************************************************

def create_and_write_to_file():
    current_directory = os.getcwd()
    file_path = os.path.join(current_directory, 'file_freee.txt')

    with open(file_path, 'w') as file:
        content = "This is the content that will be written to the file."
        file.write(content)

    return file_path
def create_and_write_to_files():
    current_directory = os.getcwd()
    file_path = os.path.join(current_directory, 'file_reee.txt')

    with open(file_path, 'w') as file:
        content = "This is the content that will be written to the file."
        file.write(content)

    return file_path
    
# ********* WebHook Section for listening to different transactions *********
@csrf_exempt
def webhooklistener(request):
    if request.method == 'POST':
        try:
            # Retrieve the request's body and parse it as JSON
            data = json.loads(request.body)
            
            # call the referal_scheduler method
            # referal_scheduler()
            
            # *****************************************************************
            def Transaction_record_func():
                Transaction_record.objects.create( #👈️ creates record of data from json 
                    transaction_id = data['data']['id'],
                    amount = data['data']['amount'],
                    fee = data['data']['fee'],
                    narration = data['data']['narration'],
                    type = data['data']['type'],
                    initiatedAt = data['data']['initiatedAt'],
                    completedAt = data['data']['completedAt'],
                    accountId = data['data']['accountId'],
                    accountName = data['data']['details']['accountName'],
                    accountNumber = data['data']['details']['accountNumber'],
                    bank_code = data['data']['details']['bank']['code'],
                    bank_name = data['data']['details']['bank']['name'],
                    status = data['data']['status'],
                    failedAt = data['data']['failedAt'],
                    reasonForFailure = data['data']['reasonForFailure'],
                    clientReference = data['data']['clientReference'],
                    transactionReference = data['data']['transactionReference'],
                    nipSessionId = data['data']['nipSessionId'],            
                )
                
            # Bill transactions
            def bills_transaction_func():
                bill_transactions.objects.create( #👈️ creates record of data from json 
                    bill_id = data['data']['id'],
                    amount = data['data']['amount'],
                    vendor_id = data['data']['vendor']['id'],
                    vendor_name = data['data']['vendor']['name'],
                    category = data['data']['category'],
                    product_id = data['data']['product']['id'],
                    product_name = data['data']['product']['name'],
                    product_vendor_id = data['data']['product']['vendor']['id'],
                    product_vendor_name = data['data']['product']['vendor']['name'],
                    product_amount_type = data['data']['product']['amount']['type'],
                    product_amount_fixed = data['data']['product']['amount']['fixed'],
                    product_amount_minimum = data['data']['product']['amount']['minimum'],
                    product_amount_maximum = data['data']['product']['amount']['maximum'],
                    product_customerIdLabel = data['data']['product']['customerIdLabel'],
                    product_category = data['data']['product']['category'],
                    product_commissionPercentage = data['data']['product']['commissionPercentage'],
                    details_customerId = data['data']['details']['customerId'],
                    details_customerName = data['data']['details']['customerName'],
                    debitAccountId = data['data']['debitAccountId'],
                    instructions = data['data']['instructions'],
                    initiatedAt = data['data']['initiatedAt'],
                    status = data['data']['status'],
                    completedAt = data['data']['completedAt'],
                    failedAt = data['data']['failedAt'],
                    reasonForFailure = data['data']['reasonForFailure'],
                    clientReference = data['data']['clientReference'],
                    transactionReference = data['data']['transactionReference'],
                    commission = data['data']['commission'],
                    
                )
                
            # Account credicting
            def virtualaAccTopup():
                AccCredicting.objects.create(#👈️ creates record of data from jso
                    # Accessing values
                    transaction_id = data["data"]["id"],
                    transaction_amount = data["data"]["transactionAmount"],
                    fee = data["data"]["fee"],
                    stamp_duty = data["data"]["stampDuty"],
                    settled_amount = data["data"]["settledAmount"],
                    currency = data["data"]["currency"],
                    transaction_type = data["data"]["type"],
                    status = data["data"]["status"],
                    narration = data["data"]["narration"],
                    account_name = data["data"]["details"]["accountName"],
                    account_number = data["data"]["details"]["accountNumber"],
                    bank_name = data["data"]["details"]["bank"]["name"],
                    bank_code = data["data"]["details"]["bank"]["code"],
                    virtual_account_id = data["data"]["virtualAccount"]["id"],
                    virtual_account_reference = data["data"]["virtualAccount"]["accountReference"],
                    virtual_account_type = data["data"]["virtualAccount"]["type"],
                    virtual_account_status = data["data"]["virtualAccount"]["status"],
                    created_at = data["data"]["virtualAccount"]["createdAt"],
                    expires_at = data["data"]["virtualAccount"]["expiresAt"],
                    virtual_account_currency = data["data"]["virtualAccount"]["currency"],
                    account_reference = data["data"]["accountReference"],
                    settled_account_id = data["data"]["settledAccountId"],
                    datetime = data["data"]["datetime"],
                    nip_session_id = data["data"]["nipSessionId"],
                    transaction_reference = data["data"]["transactionReference"]
                )
                
            # failled virtual Account redicting function
            def Acc_Credicting_fail_func():
                Acc_Credicting_fail.objects.create(
                    id=data["data"]["id"],
                    transactionAmount=data["data"]["transactionAmount"],
                    currency=data["data"]["currency"],
                    narration=data["data"]["narration"],
                    accountName=data["data"]["details"]["accountName"],
                    accountNumber=data["data"]["details"]["accountNumber"],
                    bankName=data["data"]["details"]["bank"]["name"],
                    bankCode=data["data"]["details"]["bank"]["code"],
                    virtualAccountId=data["data"]["virtualAccount"]["id"],
                    accountReference=data["data"]["virtualAccount"]["accountReference"],
                    virtualAccountName=data["data"]["virtualAccount"]["bankAccount"]["accountName"],
                    virtualAccountNumber=data["data"]["virtualAccount"]["bankAccount"]["accountNumber"],
                    virtualAccountBankCode=data["data"]["virtualAccount"]["bankAccount"]["bank"]["code"],
                    virtualAccountBankName=data["data"]["virtualAccount"]["bankAccount"]["bank"]["name"],
                    virtualAccountType=data["data"]["virtualAccount"]["type"],
                    virtualAccountStatus=data["data"]["virtualAccount"]["status"],
                    createdAt=data["data"]["virtualAccount"]["createdAt"],
                    expiresAt=data["data"]["virtualAccount"]["expiresAt"],
                    virtualAccountCurrency=data["data"]["virtualAccount"]["currency"],
                    datetime=data["data"]["datetime"],
                    nipSessionId=data["data"]["nipSessionId"],
                    transactionReference=data["data"]["transactionReference"],
                    reasonCode=data["data"]["reason"]["code"],
                    reasonMessage=data["data"]["reason"]["message"]
                )
            # *****************************************************************
                        
            if data['event'] == 'transaction.successful':
        
                Transaction_record_func()

                # get_recommended_profiles()
                
                client_reference = str(data['data']['clientReference'])
                truncated_reference = client_reference[:-4]
                detail_from_transaction = virtualAcc.objects.all().filter(transactionReference=truncated_reference)
                print(detail_from_transaction)
                detail_from_transaction.update(AccBalance=F('AccBalance')-float(data['data']['amount']))
                
                
            elif data['event'] == 'transaction.failed':
                print('NOt___successful')
                Transaction_record_func()
            elif data['event'] == 'bill-payment.successful':
                
                client_reference = str(data['data']['clientReference'])
                truncated_reference = client_reference[:-4]
                detail_from_transaction = virtualAcc.objects.all().filter(transactionReference=truncated_reference)
                print(detail_from_transaction)
                
                amount = float(data['data']['amount'])
                amount_as_int = float(amount)  # Convert to integer if needed
                detail_from_transaction.update(AccBalance=F('AccBalance') - amount_as_int)

                # detail_from_transaction.update(AccBalance=F('AccBalance')-int(data['data']['amount']))
                
                # ************
                bills_transaction_func()#******
                # ***********
            elif data['event'] == 'bill-payment.failed':    
                bills_transaction_func()
                
                client_reference = str(data['data']['clientReference'])
                truncated_reference = client_reference[:-4]
                detail_from_transaction = virtualAcc.objects.all().filter(transactionReference=truncated_reference)
                print(detail_from_transaction)
                
                amount = float(data['data']['amount'])
                amount_as_int = float(amount)  # Convert to integer if needed
                detail_from_transaction.update(AccBalance=F('AccBalance') - amount_as_int)
                
                return HttpResponse(status=200)
                
            elif data['event'] == 'virtual-account.transaction':    
                virtualaAccTopup() #***create a record in the AccCredicting table
                
                client_reference = str(data["data"]["virtualAccount"]["accountReference"])

                # truncated_reference = client_reference[:-4]
                detail_from_transaction = virtualAcc.objects.all().filter(AccountReference=str(client_reference))
                
                variable_instance = system_Variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
                virtualAccount_topup_charges = float(variable_instance.virtualAccount_topup_charges)
                
                amount = float(data["data"]["transactionAmount"]) - virtualAccount_topup_charges
                
                # amount_as_int = int(amount)  # Convert to integer if needed
                detail_from_transaction.update(AccBalance=F('AccBalance') + amount)
            
                return HttpResponse(status=200)
            
            elif data['event'] == 'virtual-account.transaction':
                Acc_Credicting_fail()
                
                return HttpResponse(status=200)
            # ...
            current_directory = os.getcwd()
            file_path = os.path.join(current_directory, 'file_worked.txt')
            
            print(data)
            
            # Return a success response
            return HttpResponse(status=200)
        except json.JSONDecodeError:
            # Return a bad request response if the request body is not valid JSON
            current_directory = os.getcwd()
            file_path = os.path.join(current_directory, 'file_didnt_work.txt')
        
            with open(file_path, 'w') as file:
                content = "Not working"
                file.write(content)
            return HttpResponseBadRequest("Invalid JSON data")
    else:
        # Return a bad request response if the request method is not POST
        return HttpResponseBadRequest("Invalid request method")
        
# ******************Data Purchase section*********************
@api_view(['POST'])
def data_purchase(request):
    # referal_scheduler() #calls an outside function to check and update the referal table
    
    variable_instance = system_Variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
    token_from_purchasing_plaform = variable_instance.token
    
    url = "https://myrechargeup.com/api/data/"
    token = token_from_purchasing_plaform
    # token = "2aa6af177b61b8b0f71ffdab11df3e84068a4a26"
    # token = "07b8fe26674f89dac74a49b874bfbc9b581f7efb"

    try:
        # Extract data from the serializer API
        serializer_data = request.data
        network_id = serializer_data.get('network_id')  
        mobile_number = serializer_data.get('mobile_number')
        plan_id = serializer_data.get('plan_id')
        transactionReference = serializer_data.get('transactionReference')
    
        # Construct the payload
        payload = {
            'network':network_id,
            'mobile_number':mobile_number,
            'plan':plan_id,
            "Ported_number": "true"
        }
  
        print(payload)
        headers = {
            'Authorization': f'Token {token}',
            'Content-Type': 'application/json'
        }
     
        # ********Section to check the referer table*********
        recom_profiles = user_referal.objects.get(Account_reference=transactionReference)
        my_recs = recom_profiles.get_recommended_profiles()
        
        print("my_recs Response>>>>>>>>>>>")
        print(my_recs)
        
        recom_len =  len(my_recs)
        recomms_rewards = recom_len * 100
        referal_no = user_referal.objects.all().filter(Account_reference=transactionReference)
        # print(referal_no.Account_reference)
        referal_no.update(numbers_refered=recom_len, Referal_bonus=recomms_rewards)
    
        print("referal_no Response>>>>>>>>>>>")
        print(referal_no)
        # *****************

        # Extract values from data response and save to DB table 
        def datatopup_extractFunc():
            Datapurchase.objects.create(
                network = data['network'],
                mobile_number = data['mobile_number'],
                plan = data['plan'],
                plan_name = data['plan_name'],
                amount = data['plan_amount'],
                id_value = data['id'],
                ident = data['ident'],
                Status = data['Status'],
                plan_network = data['plan_network'],
                create_date = data['create_date'],
                # balance_before = data['balance_before'],
                # balance_after = data['balance_after'],
                transactionReference=transactionReference 
            )
        
        # *****************************
        # data_variable_instance = Data_plan_variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
        filtered_details = virtualAcc.objects.get(transactionReference=transactionReference)
        
        MTN_price = MTN.objects.all()
        Glo_price = Glo.objects.all()
        Airtel_price = Airtel.objects.all()
        nineMobile_price =nineMobile.objects.all()
        # ****************************
    
        # Handles different plan_id conditions...
        # ************MTN Data Section
        if int(plan_id) == 213: #MTN 500. 0MB Monthly
            MTN_data_price = MTN_price.get(plan_id=213)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    # datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    print("*************data gotten successfully************")
                    # return JsonResponse(status=200)
                    return HttpResponse(status=200)
                    # return HttpResponse()
                else:
                    print("*************Failled")
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                print("****************insuficient funds")
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
            # print("****************HttpResponse done")
            # return HttpResponse(status=200)
        elif plan_id == '7': #MTN 1. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=7)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - MTN_data_price.price
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '8': #MTN 2. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=8)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '44': #MTN 3. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=44)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '11': #MTN 5. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=11)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '224': #MTN 10. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=224)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '222': #MTN 15. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=222)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '223': #MTN 15. 0GB Monthly
            MTN_data_price = MTN_price.get(plan_id=223)
            if int(filtered_details.AccBalance) >= int(MTN_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(MTN_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        # **********************Glo Data section ***************************
        elif plan_id == '241': # Glo 500MB Monthly
            Glo_data_price = Glo_price.get(plan_id=241)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '236': # Glo 1GB Monthly
            Glo_data_price = Glo_price.get(plan_id=236)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '237': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=237)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '238': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=238)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '239': # Glo 5GB Monthly
            Glo_data_price = Glo_price.get(plan_id=239)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '198': # Glo 7GB Monthly
            Glo_data_price = Glo_price.get(plan_id=198)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '240': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=240)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '200': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=200)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '201': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=201)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '202': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=202)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '225': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=225)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '226': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=226)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '227': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=227)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '228': # Glo 2GB Monthly
            Glo_data_price = Glo_price.get(plan_id=228)
            if int(filtered_details.AccBalance) >= int(Glo_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(Glo_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        # *********Airtel Data section *************************
        elif plan_id == '216': # Airtel 500MB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=216)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '217': # Airtel 1GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=217)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '145': # Airtel 1.5GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=145)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '218': # Airtel 2GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=218)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '147': # Airtel 3GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=147)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '148': # Airtel 4.5GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=148)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '219': # Airtel 5GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=219)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '229': # Airtel 6GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=229)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '233': # Airtel 10GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=233)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '163': # Airtel 11GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=163)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '231': # Airtel 20GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=231)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '165': # Airtel 40GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=165)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '230': # Airtel 110GB Monthly
            Airtel_data_price = Airtel_price.get(plan_id=230)
            if int(filtered_details.AccBalance) >= int(Airtel_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    # Subtract the amount from the virtual account
                    filtered_details.AccBalance = F('AccBalance') - int(Airtel_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        # **************************9Mobile Data Section ***************************
        elif plan_id == '182': # 9Mobile 500MB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=182)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '242': # 9Mobile 1GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=242)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '183': # 9Mobile 1.5GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=183)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '184': # 9Mobile 2GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=184)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '185': # 9Mobile 3GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=185)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '186': # 9Mobile 4.5GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=186)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '243': # 9Mobile 5GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=243)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '244': # 9Mobile 10GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=244)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '187': # 9Mobile 11GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=187)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '188': # 9Mobile 15GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=188)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '245': # 9Mobile 20GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=245)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif plan_id == '248': # 9Mobile 40GB Monthly
            _9Mobile_data_price = nineMobile_price.get(plan_id=248)
            if int(filtered_details.AccBalance) >= int(_9Mobile_data_price.price):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                print(data)
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - int(_9Mobile_data_price.price)
                    filtered_details.save()
                    datatopup_extractFunc()#call the func to save successful transaction details in the db table
                    return HttpResponse(status=200)
                else:
                    datatopup_extractFunc()#call the func to save failed transaction details in the db table
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
            # return (data)  # Return the response as JSON
        # ****************************
        print("*********Response 200 got here***********")
        # return JsonResponse({'success': 'Airtime purchase'}, status=200)
        # return JsonResponse(data)  # Return the response as JSON
        return HttpResponse(status=200)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'theres an Invalid JSON data'}, status=400)
    except requests.RequestException as e:
        # Handle request exception
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500)

# ***********Airtime topup Purchase setion *******************
@api_view(['POST'])
def airtime_topup(request):
    
    variable_instance = system_Variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
    token_from_purchasing_plaform = variable_instance.token
    
    url = "https://myrechargeup.com/api/topup/"
    # token = "2aa6af177b61b8b0f71ffdab11df3e84068a4a26"
    token = token_from_purchasing_plaform

    try:
        # Extract data from the serializer API
        serializer_data = request.data
        network_id = serializer_data.get('network_id')
        mobile_number = serializer_data.get('mobile_number')
        amount = serializer_data.get('amount')
        transactionReference = serializer_data.get('transactionReference')
    
        Ported_number = "true"
    
        # Construct the payload
        payload = {
            "network" : network_id,
            "mobile_number" : mobile_number,
            "amount" : amount,
            "Ported_number" : Ported_number,
            "airtime_type" : "VTU"
        }
  
        headers = {
            'Authorization': f'Token {token}',
            'Content-Type': 'application/json'
        }
        
        # ********Section to check the referer table*********
        recom_profiles = user_referal.objects.get(Account_reference=transactionReference)
        my_recs = recom_profiles.get_recommended_profiles()
        recom_len =  len(my_recs)
        recomms_rewards = recom_len * 100
        referal_no = user_referal.objects.all().filter(Account_reference=transactionReference)
        # print(referal_no.Account_reference)
        referal_no.update(numbers_refered=recom_len, Referal_bonus=recomms_rewards)
        #**************************************************
        
        filtered_details = virtualAcc.objects.get(transactionReference=transactionReference)
        if int(filtered_details.AccBalance) >= float(serializer_data.get('amount')):
            response = requests.post(url, headers=headers, json=payload)
            data = response.json()
            # print(data)
            
            # ****************************
            # Extract values from data response
            def data_extract():
                Airtime_topup.objects.create(
                    network = data['network'],
                    mobile_number = data['mobile_number'],
                    paid_amount = data['paid_amount'],
                    amount = data['amount'],
                    id_value = data['id'],
                    ident = data['ident'],
                    Status = data['Status'],
                    plan_network = data['plan_network'],
                    create_date = data['create_date'],
                    # balance_before = data['balance_before'],
                    # balance_after = data['balance_after'],
                    transactionReference=transactionReference 
                )

               # ****************************
        
            # if int(filtered_details.AccBalance) >= float(serializer_data.get('amount')):
            if int(filtered_details.AccBalance) >= float(serializer_data.get('amount')) and data['Status'] == "successful":
                filtered_details.AccBalance = F('AccBalance') - float(data['paid_amount'])
                # filtered_details.AccBalance = F('AccBalance') - float(serializer_data.get('amount'))
                filtered_details.save()
                
                data_extract()#call the function to save data to datatable
                # return JsonResponse({'success': 'Airtime purchase'}, status=200)
                return HttpResponse(status=200)
            else:
                data_extract()#call the function to save data to datatable
                return JsonResponse({'error': 'error buying Airtime'}, status=400)
        else:
            data_extract()#call the function to save data to datatable
            return JsonResponse({'error': 'Insufficient funds for Airtime purchase'}, status=400)
            # ****************************
    
            # HttpResponse(status=200)# Return the response as JSON
        # return JsonResponse()# Return the response as JSON
    except json.JSONDecodeError:
        return JsonResponse({'error': 'theres an Invalid JSON data'}, status=400)
    except requests.RequestException as e:
        # Handle request exception
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500)

# ***********Cable Sub setion ********************************
@api_view(['POST'])
def cablesub(request):
    
    variable_instance = system_Variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
    token_from_purchasing_plaform = variable_instance.token
    
    url = "https://myrechargeup.com/api/cablesub/"
    token = token_from_purchasing_plaform
    # token = "2aa6af177b61b8b0f71ffdab11df3e84068a4a26"
    # token = "07b8fe26674f89dac74a49b874bfbc9b581f7efb"

    try:
        # Extract data from the serializer API
        serializer_data = request.data
        smart_card_number = serializer_data.get('smart_card_number')
        cableplan_id = serializer_data.get('cableplan_id')
        cablename_id = serializer_data.get('cablename_id')
        transactionReference = serializer_data.get('transactionReference')
    
        Ported_number = "true"
    
        # Construct the payload
        payload = {
            "cablename" : cablename_id,
            "cableplan" : cableplan_id,
            "smart_card_number" : smart_card_number
        }
  
        headers = {
            'Authorization': f'Token {token}',
            'Content-Type': 'application/json'
        }

        # ****************************
        # Extract values from data response and save to DB table 
        def cableSub_extractFunc():
            CableSubing.objects.create(
                smart_card_number = data['smart_card_number'],
                cableplan = data['cableplan'],
                cablename = data['cablename'],
                amount = data['plan_amount'],
                paid_amount = data['paid_amount'],
                package = data['package'],
                id_value = data['id'],
                ident = data['ident'],
                Status = data['Status'],
                create_date = data['create_date'],
                # balance_before = data['balance_before'],
                # balance_after = data['balance_after'],
                transactionReference=transactionReference 
            )
            
            # {
            #     "id": 667,
            #     "ident": "12615e",
            #     "cablename": 1,
            #     "cableplan": 34,
            #     "package": "GOtv Smallie - Monthly",
            #     "plan_amount": "1100",
            #     "paid_amount": 1094.5,
            #     "balance_before": "2559.5",
            #     "balance_after": "1465.0",
            #     "smart_card_number": "4613561372",
            #     "Status": "successful",
            #     "create_date": "2023-08-11T21:11:54.058926",
            #     "customer_name": null
            # }
        
        filtered_details = virtualAcc.objects.get(transactionReference=transactionReference)
        
        GOTV_cable_price = GOTVPLAN.objects.all()
        DSTV_cable_price = DSTVPLAN.objects.all()
        STARTIME_cable_price = STARTIMEPLAN.objects.all()
        
        # Handle different plan_id conditions...
        # ***********GOtv Section 👇*****************
        if cableplan_id == 34: #GOtv Smallie - Monthly
            GOTV_price = GOTV_cable_price.get(cableplan_id=34)
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '16': #GOtv Jinja    
            GOTV_price = GOTV_cable_price.get(cableplan_id=16)
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '18': #GOtv Smallie
            GOTV_price = GOTV_cable_price.get(cableplan_id=18)
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '35': #GOtv Smallie - Quarterly
            GOTV_price = GOTV_cable_price.get(cableplan_id=35)
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '17': #GOtv Jolli
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()  
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '2': #GOtv Max
            GOTV_price = GOTV_cable_price.get(cableplan_id=2)  
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '47 ': #Gotv-supa-6400-monthly
            GOTV_price = GOTV_cable_price.get(cableplan_id=47)
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '36': #GOtv Smallie - Yearly
            GOTV_price = GOTV_cable_price.get(cableplan_id=36)
            if int(filtered_details.AccBalance) >= float(GOTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(GOTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        # ****************DSTV Plan section 👇********************************
        elif cableplan_id == '21': #DStv Great Wall Standalone 
            DSTV_price = DSTV_cable_price.get(cableplan_id=21)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '20': #DStv Padi
            DSTV_price = DSTV_cable_price.get(cableplan_id=20)  
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '33': #ExtraView Access
            DSTV_price = DSTV_cable_price.get(cableplan_id=33)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '32': #DStv HDPVR Access Service
            DSTV_price = DSTV_cable_price.get(cableplan_id=32)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '6': #DStv Yanga
            DSTV_price = DSTV_cable_price.get(cableplan_id=6)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '27': #DStv Yanga + ExtraView
            DSTV_price = DSTV_cable_price.get(cableplan_id=27)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '28': #DStv Padi + ExtraView
            DSTV_price = DSTV_cable_price.get(cableplan_id=28)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '19': #DStv Confam
            DSTV_price = DSTV_cable_price.get(cableplan_id=19)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '23': #DStv Asia
            DSTV_price = DSTV_cable_price.get(cableplan_id=23)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '26': #DStv Confam + ExtraView
            DSTV_price = DSTV_cable_price.get(cableplan_id=23)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '29': #DStv Compact + Extra View
            DSTV_price = DSTV_cable_price.get(cableplan_id=29)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '7': #DStv Compact
            DSTV_price = DSTV_cable_price.get(cableplan_id=7)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '8': #DStv Compact Plus
            DSTV_price = DSTV_cable_price.get(cableplan_id=8)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '31': #DStv Compact Plus - Extra View
            DSTV_price = DSTV_cable_price.get(cableplan_id=31)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '5': #DStv Premium Asia
            DSTV_price = DSTV_cable_price.get(cableplan_id=5)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '25': #DStv Premium Asia
            DSTV_price = DSTV_cable_price.get(cableplan_id=25)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '30': #DStv Premium + Extra View
            DSTV_price = DSTV_cable_price.get(cableplan_id=30)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '9': #DStv Premium
            DSTV_price = DSTV_cable_price.get(cableplan_id=9)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '24': #DStv Premium French
            DSTV_price = DSTV_cable_price.get(cableplan_id=24)
            if int(filtered_details.AccBalance) >= float(DSTV_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(DSTV_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        # ****************** STARTIMEPLAN 👇 *******************************************
        elif cableplan_id == '42': #Nova - 90 Naira - 1 Day
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=42)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '43': #Basic - 160 Naira - 1 Day
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=43)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400) 
        elif cableplan_id == '44': #Smart - 200 Naira - 1 Day
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=44)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '37': #Nova - 300 Naira - 1 Week
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=37)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '45': #Classic - 320 Naira - 1 Day
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=45)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '46': #Super - 400 Naira - 1 Day
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=46)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '38': #Basic - 600 Naira - 1 Week
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=38)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '39': #Smart - 700 Naira - 1 Week
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=39)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '14': #Nova - NOVA
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=14)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '40': #Classic - 1200 Naira - 1 Week
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=40)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '41': #Super - 1,500 Naira - 1 Week
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=41)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '12': #Basic - 1,850 Naira - 1 Month
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=12)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '13': #Smart - 2,600 Naira - 1 Month
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=13)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '11': #Classic - 2,750 Naira - 1 Month
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=1)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        elif cableplan_id == '15': #Super - 4,900 Naira - 1 Month
            STARTIME_price = STARTIME_cable_price.get(cableplan_id=15)
            if int(filtered_details.AccBalance) >= float(STARTIME_price.plan_amount):
                response = requests.post(url, headers=headers, json=payload)
                data = response.json()
                if data['Status'] == "successful":
                    filtered_details.AccBalance = F('AccBalance') - float(STARTIME_price.plan_amount)
                    filtered_details.save()
                    cableSub_extractFunc()
                    return HttpResponse(status=200)
                else:
                    cableSub_extractFunc()
                    return JsonResponse({'Status': 'DataTopup Failled'}, status=400)
            else:
                cableSub_extractFunc()
                return JsonResponse({'error': 'Insufficient funds'}, status=400)
        # return HttpResponse(status=200)
        print("?>>>>>>>>>>>>>>>>>>>.got to thid ppint<<")
        # return HttpResponse(status=200)
        return Response(payload)
        # return JsonResponse({'error': 'theres an Invalid JSON data'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'theres an Invalid JSON data'}, status=400)
    except requests.RequestException as e:
        # Handle request exception
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500)

# ***********Utility bill Purchase setion ********************
@api_view(['POST'])
def Utility_bill(request):
    variable_instance = system_Variable.objects.first()  # Retrieves the first (and presumably only) instance of system_Variable
    token_from_purchasing_plaform = variable_instance.token
    
    url = "https://myrechargeup.com/api/billpayment/"
    token = token_from_purchasing_plaform
    # token = "2aa6af177b61b8b0f71ffdab11df3e84068a4a26"
    # token = "07b8fe26674f89dac74a49b874bfbc9b581f7efb"

    try:
        # Extract data from the serializer API
        serializer_data = request.data
        disco = serializer_data.get('disco')
        amount = serializer_data.get('amount')
        meter_number = serializer_data.get('meter_number')
        MeterType = serializer_data.get('MeterType')
        transactionReference = serializer_data.get('transactionReference')
    
        # Construct the payload
        payload = {
            "disco_name": disco,
            "amount": amount,
            "meter_number": meter_number,
            "MeterType": MeterType
        }
  
        print("payload")
        print(payload)
        headers = {
            'Authorization': f'Token {token}',
            'Content-Type': 'application/json'
        }
    
        # ****************************
        # Extract values from data response
        def data_extract():
            UtilityBillPayment.objects.create(
                meter_number = data['meter_number'],
                paid_amount = data['paid_amount'],
                amount = data['amount'],
                id_value = data['id'],
                ident = data['ident'],
                Status = data['Status'],
                disco = data['disco'],
                MeterType = data['MeterType'],
                create_date = data['create_date'],
                # balance_before = data['balance_before'],
                # balance_after = data['balance_after'],
                transactionReference=transactionReference 
            )

        # ****************************
        filtered_details = virtualAcc.objects.get(transactionReference=transactionReference)
        if int(filtered_details.AccBalance) >= float(serializer_data.get('amount')):
            response = requests.post(url, headers=headers, json=payload)
            data = response.json()
            if data['Status'] == "successful":
                filtered_details.AccBalance = F('AccBalance') - float(data['paid_amount'])
                filtered_details.save()
                data_extract()#call the function to save data to datatable
                return HttpResponse(status=200)
            else:
                data_extract()#call the function to save data to datatable
                return JsonResponse({'error': 'electric bill purchase Failed'}, status=400)
        else:
            return JsonResponse({'error': 'Insufficient funds for purchase'}, status=400)
        return JsonResponse(data)# Return the response as JSON
    except json.JSONDecodeError:
        return JsonResponse({'error': 'theres an Invalid JSON data'}, status=400)
    except requests.RequestException as e:
        # Handle request exception
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500)

class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # Logout the user
        request.user.auth_token.delete()
        return Response({'message': 'User logged out successfully.'}, status=status.HTTP_200_OK)

class PasswordRestConfirm(TemplateView):
    template_name = 'passwordreset/password_reset_confirm.html'
    
    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.session['reset_link'] is not None:
            get_cookies = self.request.session['reset_link']
            print("**********************get_cookies")
            data.update({'token': get_cookies})
        return data

class CustomPasswordResetView:
    @receiver(reset_password_token_created)
    def password_reset_token_created(sender, reset_password_token, *args, **kwargs):
        """
          Handles password reset tokens
          When a token is created, an e-mail needs to be sent to the user
        """
        print(">>>>>>>>>>>>>>>>reset_password_token.key")
        print(reset_password_token.key)
        # send an e-mail to the user
        context = {
            'current_user': reset_password_token.user,
            'username': reset_password_token.user.username,
            'email': reset_password_token.user.email,
            'reset_password_url': reset_password_token.key,
            # 'site_name': site_shortcut_name,
            # 'site_domain': site_url
        }

        # render email text
        email_html_message = render_to_string('email/user_reset_password.html', context)
        email_plaintext_message = render_to_string('email/user_reset_password.txt', context)

        msg = EmailMultiAlternatives(
            # title:
            "Password Reset for Swiftaccess",
            # message:
            email_plaintext_message,
            # from:
            "noreply@swiftaccess.online",
            # to:
            [reset_password_token.user.email]
        )
        msg.attach_alternative(email_html_message, "text/html")
        msg.send()

class CustomPasswordTokenVerificationView(APIView):
    """
      An Api View which provides a method to verifiy that a given pw-reset token is valid before actually confirming the
      reset.
    """
    throttle_classes = ()
    permission_classes = ()
    parser_classes = (parsers.FormParser, parsers.MultiPartParser, parsers.JSONParser,)
    renderer_classes = (renderers.JSONRenderer,)
    serializer_class = CustomTokenSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data['token']

        # get token validation time
        password_reset_token_validation_time = get_password_reset_token_expiry_time()

        # find token
        reset_password_token = ResetPasswordToken.objects.filter(key=token).first()

        if reset_password_token is None:
            return Response({'status': 'invalid'}, status=status.HTTP_404_NOT_FOUND)

        # check expiry date
        expiry_date = reset_password_token.created_at + timedelta(hours=password_reset_token_validation_time)

        if timezone.now() > expiry_date:
            # delete expired token
            reset_password_token.delete()
            return Response({'status': 'expired'}, status=status.HTTP_404_NOT_FOUND)

        # check if user has password to change
        if not reset_password_token.user.has_usable_password():
            return Response({'status': 'irrelevant'})

        validated_user = reset_password_token.user  # Rename the user as 'validated_user'

        return Response(status=200)  # Return the validated user 
        # return JsonResponse({'status': 'OK', 'validated_user'})  # Return the validated user 
        
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def user_change_password(request):
    serializer = ChangePasswordSerializer(data=request.data)

    if serializer.is_valid():
        token = serializer.validated_data.get("token")  # Get the token from the serializer

        # Logic to validate the token and obtain the user
        reset_password_token = ResetPasswordToken.objects.filter(key=token).first()

        if reset_password_token is None:
            return Response({"message": "Token is invalid or expired."}, status=status.HTTP_400_BAD_REQUEST)

        user = reset_password_token.user

        # Check if the old password is correct
        if not user.check_password(serializer.data.get("old_password")):
            return Response({"message": "Old password is incorrect."}, status=status.HTTP_400_BAD_REQUEST)

        # Set the new password
        user.set_password(serializer.data.get("new_password"))
        user.save()

        # Delete the used token (if needed)
        reset_password_token.delete()

        return Response({"message": "Password changed successfully."}, status=status.HTTP_200_OK)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt
@api_view(['POST'])
def ChangePasswordView(request):
    serializer = ChangePasswordSerializer(data=request.data)
    if serializer.is_valid():
        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']
        account_reference = serializer.validated_data['account_reference']

        # Retrieve the user by their Account_reference
        user = CustomUser.objects.all().get(Account_reference=account_reference)
        print(">>>>>>>>>>>>>>>>>>>>user")
        print(user)
        print(user.email)
        authenticated_user = authenticate(username=user.email, password=old_password)
        pass
        if user is not None:
            authenticated_user = authenticate(username=user.email, password=old_password)

            # if user is not None:
            if authenticated_user is not None:
                # If the user exists and old password matches, set the new password
                user.set_password(new_password)
                user.save()
                return Response(status=200)
            else:
                return Response({'message': 'Invalid old password.'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'message': 'User with the provided email/account_reference does not exist.'}, status=status.HTTP_400_BAD_REQUEST)
        # return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt
@api_view(['POST'])
def AccountDeletion(request):
    serializer = DeleteAccountSerializer(data=request.data)
    if serializer.is_valid():
        gotten_password = serializer.validated_data['password']
        account_reference = serializer.validated_data['account_reference']

        # Retrieve the user by their Account_reference
        user = CustomUser.objects.all().get(Account_reference=account_reference)
        if user is not None:
            authenticated_user = authenticate(username=user.email, password=gotten_password)

            # if user is not None:
            if authenticated_user is not None:
                # If the user exists and old password matches, set the new password
                user.is_active = False  #sets the is_active field to False
                user.save()
                return Response(status=200)
            else:
                return Response({'message': 'Invalid password.'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'message': 'User with the provided email/account_reference does not exist.'}, status=status.HTTP_400_BAD_REQUEST)




