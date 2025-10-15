from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import ugettext_lazy as _
import uuid
import secrets
import random
from .utils import generate_ref_code
from datetime import date
from django.dispatch import receiver
from django.db.models.signals import post_save

from .managers import CustomUserManager
 
class CustomUser(AbstractUser):
    username = models.CharField(max_length=50)    
    email = models.EmailField(_('email address'), unique=True)    
    
    get_rand1 = x = uuid.uuid4()
    get_rand1 = str(x)[:8]
    
    get_rand2 = x = uuid.uuid4()
    get_rand2 = str(x)[:8]

    USERNAME_FIELD = 'email'    
    REQUIRED_FIELDS = ['username','Fullname','phone_number','Address',]

    objects = CustomUserManager()

    Fullname = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=15)
    Address = models.CharField(max_length=200)
    Account_reference = models.CharField(max_length=36, blank=True, null=True, )
    referer_code = models.CharField(max_length=36, blank=True, null=True, )
    Account_id = models.CharField(max_length=36, blank=True, null=True, default=get_rand2)
    
    class Meta:
        swappable = 'AUTH_USER_MODEL'
        
        
    
    def __str__(self):
        return self.username 
        

class virtualAcc(models.Model):
    AccBalance = models.CharField(max_length=40,default=0)
    AccName = models.CharField(max_length=40,null=True, blank=True)
    AccNumber = models.CharField(max_length=40,null=True, blank=True)
    bankName = models.CharField(max_length=40,null=True, blank=True)
    transactionReference = models.CharField(max_length=36, null=True, blank=True)
    AccountReference = models.CharField(max_length=36, null=True, blank=True)

    
successful = "successful"
failed = "failed"
pending = "pending"
transaction_status = [(successful,'successful') ,(failed,'failed'),(pending,'pending')]

class Transaction_record(models.Model):
    transaction_id = models.CharField(max_length=36)
    amount = models.CharField(max_length=15,null=True,blank=True)
    fee = models.CharField(max_length=15,null=True,blank=True)
    narration = models.CharField(max_length=100,null=True,blank=True)
    type = models.CharField(max_length=30,null=True,blank=True)
    initiatedAt = models.CharField(default=date.today,max_length=100)
    completedAt = models.CharField(default=date.today,max_length=50)
    accountId = models.CharField(max_length=36,null=True,blank=True)
    accountName = models.CharField(max_length=30,null=True,blank=True)
    accountNumber = models.CharField(max_length=20,null=True,blank=True)
    bank_code = models.CharField(max_length=36,null=True,blank=True)
    bank_name = models.CharField(max_length=25,null=True,blank=True)
    status = models.CharField(max_length=20, default=None, choices=transaction_status,null=True,blank=True)
    failedAt = models.CharField(max_length=25, null=True,blank=True)
    reasonForFailure = models.CharField(max_length=25, null=True,blank=True)
    clientReference = models.CharField(max_length=36, null=True,blank=True)
    transactionReference = models.CharField(max_length=36, null=True,blank=True)
    nipSessionId = models.CharField(max_length=100, null=True,blank=True)

class bill_transactions(models.Model):    
    bill_id = models.CharField(max_length=36,null=True,blank=True)
    amount = models.CharField(max_length=15,null=True,blank=True)
    vendor_id = models.CharField(max_length=36,null=True,blank=True)
    vendor_name = models.CharField(max_length=25,null=True,blank=True)
    category = models.CharField(max_length=25,null=True,blank=True)
    product_id = models.CharField(max_length=36,null=True,blank=True)
    product_name = models.CharField(max_length=25,null=True,blank=True)
    product_vendor_id = models.CharField(max_length=36,null=True,blank=True)
    product_vendor_name = models.CharField(max_length=25,null=True,blank=True)
    product_amount_type = models.CharField(max_length=25,null=True,blank=True)
    product_amount_fixed = models.CharField(max_length=25,null=True,blank=True)
    product_amount_minimum = models.CharField(max_length=25,null=True,blank=True)
    product_amount_maximum = models.CharField(max_length=25,null=True,blank=True)
    product_customerIdLabel = models.CharField(max_length=25,null=True,blank=True)
    product_category = models.CharField(max_length=25,null=True,blank=True)
    product_commissionPercentage = models.CharField(max_length=25,null=True,blank=True)
    details_customerId = models.CharField(max_length=36,null=True,blank=True)
    details_customerName = models.CharField(max_length=25,null=True,blank=True)
    debitAccountId = models.CharField(max_length=36,null=True,blank=True)
    instructions = models.CharField(max_length=25,null=True,blank=True)
    initiatedAt = models.CharField(max_length=100,null=True,blank=True)
    status = models.CharField(max_length=25,null=True,blank=True)
    completedAt = models.CharField(max_length=35,null=True,blank=True)
    failedAt = models.CharField(max_length=50,null=True,blank=True)
    reasonForFailure = models.CharField(max_length=25,null=True,blank=True)
    clientReference = models.CharField(max_length=36,null=True,blank=True)
    transactionReference = models.CharField(max_length=36,null=True,blank=True)
    commission = models.CharField(max_length=25,null=True,blank=True)

class AccCredicting(models.Model):
    transaction_id = models.CharField(max_length=100,null=True,blank=True)
    transaction_amount = models.DecimalField(max_digits=10, decimal_places=2,null=True,blank=True)
    fee = models.DecimalField(max_digits=10, decimal_places=2,null=True,blank=True)
    stamp_duty = models.DecimalField(max_digits=10, decimal_places=2,null=True,blank=True)
    settled_amount = models.DecimalField(max_digits=10, decimal_places=2,null=True,blank=True)
    currency = models.CharField(max_length=10,null=True,blank=True)
    transaction_type = models.CharField(max_length=15,null=True,blank=True)
    status = models.CharField(max_length=20,null=True,blank=True)
    narration = models.CharField(max_length=255,null=True,blank=True)
    account_reference = models.CharField(max_length=100,null=True,blank=True)
    account_name = models.CharField(max_length=255,null=True,blank=True)
    account_number = models.CharField(max_length=30,null=True,blank=True)
    bank_name = models.CharField(max_length=100,null=True,blank=True)
    bank_code = models.CharField(max_length=20,null=True,blank=True)
    virtual_account_id = models.CharField(max_length=100,null=True,blank=True)
    virtual_account_reference = models.CharField(max_length=100,null=True,blank=True)
    virtual_account_type = models.CharField(max_length=50,null=True,blank=True)
    virtual_account_status = models.CharField(max_length=50,null=True,blank=True)
    created_at = models.CharField(max_length=30,null=True,blank=True)
    expires_at = models.CharField(max_length=30,null=True,blank=True)
    virtual_account_currency = models.CharField(max_length=40,null=True,blank=True)
    settled_account_id = models.CharField(max_length=100,null=True,blank=True)
    datetime = models.CharField(max_length=50)
    nip_session_id = models.CharField(max_length=500,null=True,blank=True)
    transaction_reference = models.CharField(max_length=100,null=True,blank=True)

    def __str__(self):
        return self.transaction_id

class Acc_Credicting_fail(models.Model):
    transaction_id = models.CharField(max_length=255,null=True,blank=True)
    transactionAmount = models.CharField(max_length=20,null=True,blank=True)
    currency = models.CharField(max_length=20,null=True,blank=True)
    narration = models.CharField(max_length=255,null=True,blank=True)
    accountName = models.CharField(max_length=50,null=True,blank=True)
    accountNumber = models.CharField(max_length=20,null=True,blank=True)
    bankName = models.CharField(max_length=50,null=True,blank=True)
    bankCode = models.CharField(max_length=20,null=True,blank=True)
    virtualAccountId = models.CharField(max_length=255,null=True,blank=True)
    accountReference = models.CharField(max_length=255,null=True,blank=True)
    virtualAccountName = models.CharField(max_length=50,null=True,blank=True)
    virtualAccountNumber = models.CharField(max_length=20,null=True,blank=True)
    virtualAccountBankCode = models.CharField(max_length=20,null=True,blank=True)
    virtualAccountBankName = models.CharField(max_length=50,null=True,blank=True)
    virtualAccountType = models.CharField(max_length=20,null=True,blank=True)
    virtualAccountStatus = models.CharField(max_length=20,null=True,blank=True)
    createdAt = models.DateTimeField(null=True,blank=True)
    expiresAt = models.DateTimeField(null=True)
    virtualAccountCurrency = models.CharField(max_length=20,null=True,blank=True)
    datetime = models.DateTimeField(null=True,blank=True)
    nipSessionId = models.CharField(max_length=255,null=True,blank=True)
    transactionReference = models.CharField(max_length=255, null=True)
    reasonCode = models.CharField(max_length=255,null=True,blank=True)
    reasonMessage = models.CharField(max_length=255,null=True,blank=True)

    def __str__(self):
        return self.id
    
        
NONE = 'None'        
pending = 'pending'
paid = "paid"
rejected = "rejected"
bonu_status = [(NONE,'NONE'),(pending,'pending'), (paid,'paid') ,(rejected,'rejected')]      
   
swift_account = "swift_account"
bank_account = "bank_account"
pay_mode = [(swift_account,'swift_account') ,(bank_account,'bank_account')]

class user_referal(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    recommended_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name='ref_by')
    created = models.DateTimeField(auto_now_add=True)
    code = models.CharField (max_length=36, blank=True)
    date_refered = models.DateTimeField(auto_now_add=True)
    numbers_refered = models.IntegerField(null=True, blank=True, default=0)
    Referal_bonus = models.IntegerField(null=True, blank=True, default=0)
    request_bonus = models.BooleanField(default=False)
    payment_status = models.CharField(max_length=20, default='NONE', choices=bonu_status)
    payment_mode_requested  = models.CharField(max_length=20, default='None', choices=pay_mode)
    requested_bonus = models.IntegerField(null=True, blank=True, default=0)
    total_withdrawed_bonus = models.IntegerField(null=True, blank=True, default=0)
    accountNumber = models.CharField(max_length=15,null=True, blank=True, default=0)
    Bank = models.CharField(max_length=15,null=True, blank=True, default=0)
    Account_reference = models.CharField(max_length=36,null=True, blank=True, default=0)
    

    def __str__(self):
        return str(self.user) + str(self.code) + str(self.request_bonus)
        
    # Referral code generation section
    def recommend_tree(self):
        prof_items = user_referal.objects.get(self.recommended_by)

    def get_recommended_profiles(self):
        qs = user_referal.objects.all()
        my_recomms = []
        for recom_prof in qs:
            if recom_prof.recommended_by == self.user:
                my_recomms.append(recom_prof)
        return my_recomms

    def save (self, *args, **kwargs):
        if self.code == '':
            # code = generate_ref_code() 
            # self.code = self.user.username + code #combines username & 3 random digits to form referal code 
            self.code = self.user.username #combines username & 3 random digits to form referal code 
            self.Account_reference = self.user.Account_reference #saves Account_reference from user
            
        # if not self.recommended_by:
        self.recommended_by = self.user.referer_code  # Check if the user has a referer_code and assign it to recommended_by field
                        
        super().save(*args, **kwargs)
    
 
class ReferalPaymentRecord(models.Model):
    amount = models.IntegerField()
    date_withdrawed = models.DateTimeField(null=True,blank=True)
    mode = models.CharField(max_length=36,null=True,blank=True, choices=pay_mode)
    transactionReference = models.CharField(max_length=36,null=True,blank=True)

class Datapurchase(models.Model):
    network = models.CharField(max_length=36,null=True,blank=True)
    mobile_number = models.CharField(max_length=36,null=True,blank=True)
    plan = models.CharField(max_length=36,null=True,blank=True)
    amount = models.CharField(max_length=20,null=True,blank=True)
    transactionReference = models.CharField(max_length=36,null=True,blank=True)
    Status = models.CharField(max_length=20,null=True,blank=True)
    plan_network = models.CharField(max_length=20,null=True,blank=True)
    create_date = models.CharField(max_length=50,null=True,blank=True)
    plan_name = models.CharField(max_length=20,null=True,blank=True)
    ident = models.CharField(max_length=100,null=True,blank=True)
    id_value = models.CharField(max_length=36,null=True,blank=True)
    
    # "balance_before": "150.0",
    # "balance_after": "29.0",
  
class Airtime_topup(models.Model):
    id_value = models.CharField(max_length=36,null=True,blank=True)
    airtime_type = models.CharField(max_length=20,null=True,blank=True,default="VTU")
    ident = models.CharField(max_length=100,null=True,blank=True)
    network = models.CharField(max_length=36,null=True,blank=True)
    paid_amount = models.CharField(max_length=36,null=True,blank=True)
    mobile_number = models.CharField(max_length=36,null=True,blank=True)
    amount = models.CharField(max_length=20,null=True,blank=True)
    plan_network = models.CharField(max_length=20,null=True,blank=True)
    Status = models.CharField(max_length=20,null=True,blank=True)
    create_date = models.CharField(max_length=50,null=True,blank=True)
    transactionReference = models.CharField(max_length=36,null=True,blank=True)
    
  
class UtilityBillPayment(models.Model):
    id_value = models.CharField(max_length=36,null=True,blank=True)
    ident = models.CharField(max_length=100,null=True,blank=True)
    paid_amount = models.CharField(max_length=36,null=True,blank=True)
    meter_number = models.CharField(max_length=36,null=True,blank=True)
    paid_amount = models.CharField(max_length=36,null=True,blank=True)
    amount = models.CharField(max_length=20,null=True,blank=True)
    disco = models.CharField(max_length=20,null=True,blank=True)
    MeterType = models.CharField(max_length=20,null=True,blank=True)
    Status = models.CharField(max_length=20,null=True,blank=True)
    create_date = models.CharField(max_length=50,null=True,blank=True)
    transactionReference = models.CharField(max_length=36,null=True,blank=True)
    
class CableSubing(models.Model):
    id_value = models.CharField(max_length=36,null=True,blank=True)
    smart_card_number = models.CharField(max_length=20,null=True,blank=True)
    ident = models.CharField(max_length=100,null=True,blank=True)
    cablename = models.CharField(max_length=36,null=True,blank=True)
    package = models.CharField(max_length=36,null=True,blank=True)
    cableplan = models.CharField(max_length=36,null=True,blank=True)
    amount = models.CharField(max_length=20,null=True,blank=True)
    paid_amount = models.CharField(max_length=20,null=True,blank=True)
    Status = models.CharField(max_length=20,null=True,blank=True)
    create_date = models.CharField(max_length=50,null=True,blank=True)
    transactionReference = models.CharField(max_length=36,null=True,blank=True)
    
    
class system_Variable(models.Model):
    virtualAccount_topup_charges = models.CharField(max_length=20,null=True,blank=True)
    referer_bonus = models.CharField(max_length=20,null=True,blank=True)
    numbers_to_refer = models.IntegerField()
    token = models.CharField(max_length=100,null=True,blank=True)

# DB object model for creating Data plan table
class Data_plan_variable(models.Model):
    MTN_500MB_price = models.IntegerField()
    MTN_1GB_price = models.IntegerField()
    MTN_2GB_price = models.IntegerField()
    MTN_3GB_price = models.IntegerField()
    MTN_5GB_price = models.IntegerField()
    MTN_10GB_price = models.IntegerField()
    MTN_15GB_price = models.IntegerField()
    MTN_20GB_price = models.IntegerField()
    Glo_500MB_price = models.IntegerField()
    Glo_1GB_price = models.IntegerField()
    Glo_2GB_price = models.IntegerField()
    Glo_3GB_price = models.IntegerField()
    Glo_5GB_price = models.IntegerField()
    Glo_7GB_price = models.IntegerField()
    Glo_10GB_price = models.IntegerField()
    Glo_12GB_price = models.IntegerField()
    Glo_16pt_5GB_price = models.IntegerField()
    Glo_25GB_price = models.IntegerField()
    Glo_42GB_price = models.IntegerField()
    Glo_78GB_price = models.IntegerField()
    Glo_100GB_price = models.IntegerField()
    Glo_115GB_price = models.IntegerField()
    Airtel_500MB_price = models.IntegerField()
    Airtel_1GB_price = models.IntegerField()
    Airtel_1pt_5GB_price = models.IntegerField()
    Airtel_2GB_price = models.IntegerField()
    Airtel_3GB_price = models.IntegerField()
    Airtel_5GB_price = models.IntegerField()
    Airtel_4pt_5GB_price = models.IntegerField()
    Airtel_6GB_price = models.IntegerField()
    Airtel_10GB_price = models.IntegerField()
    Airtel_11GB_price = models.IntegerField()
    Airtel_20GB_price = models.IntegerField()
    Airtel_40GB_price = models.IntegerField()
    Airtel_110GB_price = models.IntegerField()
    _9Mobile_500MB_price = models.IntegerField()
    _9Mobile_1GB_price = models.IntegerField()
    _9Mobile_1pt_5GB_price = models.IntegerField()
    _9Mobile_2GB_price = models.IntegerField()
    _9Mobile_3GB_price = models.IntegerField()
    _9Mobile_4pt_5GB_price = models.IntegerField()
    _9Mobile_5GB_price = models.IntegerField()
    _9Mobile_10GB_price = models.IntegerField()
    _9Mobile_11GB_price = models.IntegerField()
    _9Mobile_15GB_price = models.IntegerField()
    _9Mobile_20GB_price = models.IntegerField()
    _9Mobile_40GB_price = models.IntegerField()
    
    
class CableSubPriceVariable(models.Model):
    # GOTV peice moedels👇
    GOtv_Smallie_Monthly_price = models.IntegerField()
    GOtv_Jinja_price = models.IntegerField()
    GOtv_Smallie_price = models.IntegerField()
    GOtv_Smallie_Quarterly_price = models.IntegerField()
    GOtv_Jolli_price = models.IntegerField()
    GOtv_Max_price = models.IntegerField()
    Gotv_supa_monthly_price = models.IntegerField()
    GOtv_Smallie_Yearly_price = models.IntegerField()
    # DSTV price models 👇
    DStv_Great_Wall_Standalone_price = models.IntegerField()
    DStv_Padi_price = models.IntegerField()
    ExtraView_Access_price = models.IntegerField()
    DStv_HDPVR_Access_Service_price = models.IntegerField()
    DStv_Yanga_price = models.IntegerField()
    DStv_Yanga_ExtraView_price = models.IntegerField()
    DStv_Padi_plus_ExtraView_price = models.IntegerField()
    DStv_Confam_price = models.IntegerField()
    DStv_Asia_price = models.IntegerField()
    DStv_Confam_plus_ExtraView_price = models.IntegerField()
    DStv_Compact_plus_Extra_View_price = models.IntegerField()
    DStv_Compact_price = models.IntegerField()
    DStv_Compact_Plus_price = models.IntegerField()
    DStv_Compact_Plus_Extra_View_price2 = models.IntegerField()#**************************
    DStv_Asia_Bouqet_price = models.IntegerField()
    DStv_Premium_Asia_price = models.IntegerField()
    DStv_Premium_plus_Extra_View_price = models.IntegerField()
    DStv_Premium_price = models.IntegerField()
    DStv_Premium_French_price = models.IntegerField()
    # STARTIMES price models 👇
    Nova_1_Day_price = models.IntegerField()
    Basic_1_Day_price = models.IntegerField()
    Smart_1_Day_price = models.IntegerField()
    Nova_1_Week_price = models.IntegerField()
    Classic_1_Day_price = models.IntegerField()
    Super_1_Day_price = models.IntegerField()
    Basic_1_Week_price = models.IntegerField()
    Smart_1_Week_price = models.IntegerField()
    Nova_1_Month_price = models.IntegerField()
    Classic_1_Week_price = models.IntegerField()
    Super_1_Week_price = models.IntegerField()
    Basic_1_Month_price = models.IntegerField()
    Smart_1_Month_price = models.IntegerField()
    Classic_1_Month_price = models.IntegerField()
    Super_1_Month_price = models.IntegerField()

class TelecomPlan(models.Model):
    plan_id = models.IntegerField()
    network_id = models.IntegerField()
    plan_network = models.CharField(max_length=36)
    plan = models.CharField(max_length=36)
    price = models.IntegerField()

    class Meta:
        abstract = True  # This makes it an abstract base class

class MTN(TelecomPlan):
    pass

class Glo(TelecomPlan):
    pass

class Airtel(TelecomPlan):
    pass

class nineMobile(TelecomPlan):
    pass


class DataPlanList(models.Model):
    MTN = models.OneToOneField(MTN, on_delete=models.CASCADE)
    Glo = models.OneToOneField(Glo, on_delete=models.CASCADE)
    Airtel = models.OneToOneField(Airtel, on_delete=models.CASCADE)
    _9Mobile = models.OneToOneField(nineMobile, on_delete=models.CASCADE)
    
class CabelPlan(models.Model):
    cableplan_id = models.IntegerField()
    cablename_id = models.IntegerField()
    cable = models.CharField(max_length=36)
    package = models.CharField(max_length=36)
    plan_amount = models.IntegerField()
    
    class Meta:
        abstract = True  # This makes it an abstract base class

class GOTVPLAN(CabelPlan):
    pass

class DSTVPLAN(CabelPlan):
    pass

class STARTIMEPLAN(CabelPlan):
    pass





    