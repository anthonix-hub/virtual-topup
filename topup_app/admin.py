from django.contrib import admin
# from topup_app.models import CustomUser
from topup_app.models import *

admin.site.site_header = " Swift Access control Portal "
admin.site.index_title = " Welcome to Swift Access Admin-Panel "



class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'Fullname','phone_number','email', 'Account_reference','last_login','date_joined','is_active','is_staff','is_superuser',)
    # list_display = ('username', 'Fullname','phone_number','email', 'Account_reference','last_login','date_joined','is_active','is_staff','is_superuser','groups')
    

class virtualAccAdmin(admin.ModelAdmin):
    list_display = ('AccName', 'AccBalance','AccNumber', 'bankName', 'transactionReference')
    
class BillAdmin(admin.ModelAdmin):
    list_display = ('vendor_name', 'product_name',)
    
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('accountName', 'accountNumber', )
    
class system_VariableAdmin(admin.ModelAdmin):
    list_display = ('virtualAccount_topup_charges', 'referer_bonus','numbers_to_refer','token' )
    
class user_referalAdmin(admin.ModelAdmin):
    list_display = ('user', 'recommended_by', 'created', 'code', 
                    'date_refered', 'Referal_bonus', 'numbers_refered', 'request_bonus',
                    'requested_bonus' , 'total_withdrawed_bonus' ,'payment_status'
                    )

class MTNAdminDisplay(admin.ModelAdmin):
    list_display = ('plan_network', 'plan','price', 'plan_id')
    
class GloAdminDisplay(admin.ModelAdmin):
    list_display = ('plan_network', 'plan','price', 'plan_id')
    
class AirtelAdminDisplay(admin.ModelAdmin):
    list_display = ('plan_network', 'plan','price', 'plan_id')
    
class nineMobileAdminDisplay(admin.ModelAdmin):
    list_display = ('plan_network', 'plan','price', 'plan_id')
    
class GOTVAdminDisplay(admin.ModelAdmin):
    list_display = ('cable','package', 'plan_amount', 'cableplan_id')
    
class DSTVAdminDisplay(admin.ModelAdmin):
    list_display = ('cable','package', 'plan_amount', 'cableplan_id')
    
class STARTIMEAdminDisplay(admin.ModelAdmin):
    list_display = ('cable','package', 'plan_amount', 'cableplan_id')
    
class CableAdminDisplay(admin.ModelAdmin):
    list_display = ('smart_card_number','package', 'amount', 'Status','create_date')
    
class DatadminDisplay(admin.ModelAdmin):
    list_display = ('mobile_number','plan', 'amount', 'Status','plan_name','transactionReference','create_date')
    
class AirtimeminDisplay(admin.ModelAdmin):
    list_display = ('mobile_number','airtime_type', 'amount', 'network','plan_network','transactionReference','create_date')
    
class AccountCreditingDisplay(admin.ModelAdmin):
    list_display = ('transaction_reference','transaction_amount', 'currency', 'stamp_duty','transaction_type','narration','status','bank_name','account_name','account_number','created_at')
    
# models = [CustomUser,CustomUserAdmin]
admin.site.register(CustomUser,CustomUserAdmin)
admin.site.register(virtualAcc, virtualAccAdmin)
admin.site.register(bill_transactions, BillAdmin)
admin.site.register(Transaction_record, TransactionAdmin)
admin.site.register(user_referal, user_referalAdmin)
admin.site.register(Datapurchase,DatadminDisplay)
admin.site.register(Airtime_topup,AirtimeminDisplay)
admin.site.register(CableSubing,CableAdminDisplay)
admin.site.register(UtilityBillPayment)
admin.site.register(GOTVPLAN, GOTVAdminDisplay)
admin.site.register(DSTVPLAN, DSTVAdminDisplay)
admin.site.register(STARTIMEPLAN, STARTIMEAdminDisplay)
# admin.site.register(CableSubPriceVariable)
admin.site.register(AccCredicting,AccountCreditingDisplay)
admin.site.register(Acc_Credicting_fail)
# admin.site.register(Data_plan_variable)
admin.site.register(MTN, MTNAdminDisplay)
admin.site.register(Glo, GloAdminDisplay)
admin.site.register(Airtel, AirtelAdminDisplay)
admin.site.register(nineMobile, nineMobileAdminDisplay)
admin.site.register(system_Variable, system_VariableAdmin)
# admin.site.register(DataPlanList)
# admin.site.register(models)

# admin.site.unregister(group)