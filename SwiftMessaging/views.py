from django.shortcuts import render



def email_sending(request):
    return render(request, 'SwiftMessaging/emailTemplate.html')