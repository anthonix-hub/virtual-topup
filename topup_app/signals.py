from django.contrib.auth.models import User
from django.db.models.signals import post_save
from topup_app.models import user_referal,CustomUser
from django.dispatch import receiver
import logging

from django.core.mail import EmailMultiAlternatives
# from django.dispatch import receiver
from django.template.loader import render_to_string
from django.urls import reverse

from django_rest_passwordreset.signals import reset_password_token_created

       
@receiver(post_save, sender= CustomUser)
def post_save_create_profile(sender, instance, created, *args, **kwargs):
    if created:
        user_referal.objects.create(user=instance)
        
    
    # Logging statement to check if the signal is executed
    logger = logging.getLogger('django')
    logger.info(f"Signal executed for user: {instance}")
    

# @receiver(reset_password_token_created)
# def password_reset_token_created(sender, instance, reset_password_token, *args, **kwargs):
#     """
#     Handles password reset tokens
#     When a token is created, an e-mail needs to be sent to the user
#     :param sender: View Class that sent the signal
#     :param instance: View Instance that sent the signal
#     :param reset_password_token: Token Model Object
#     :param args:
#     :param kwargs:
#     :return:
#     """
#     print(">>>>>>>>>>>>>>>>reset_password_token.key")
#     print(reset_password_token.key)
#     # send an e-mail to the user
#     context = {
#         'current_user': reset_password_token.user,
#         'username': reset_password_token.user.username,
#         'email': reset_password_token.user.email,
#         'reset_password_url': reset_password_token.key,
#             # instance.request.build_absolute_uri(reverse('password_reset:reset-password-confirm')),reset_password_token.key)
#     }

#     # link = context['reset_password_url'].split("/")[6].split("=")[1]
#     # instance.request.session['reset_link'] = link #This what I did to store the token
    
#     # render email text
#     email_html_message = render_to_string('email/password_reset_email.html', context)
#     email_plaintext_message = render_to_string('email/password_reset_email.txt', context)

#     msg = EmailMultiAlternatives(
#         # title:
#         "Password Reset for {title}".format(title="Swiftaccess"),
#         # message:
#         email_plaintext_message,
#         # from:
#         "support@swiftaccess.online",
#         # to:
#         [reset_password_token.user.email]
#     )
#     msg.attach_alternative(email_html_message, "text/html")
#     msg.send()
    
    