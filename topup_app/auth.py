import jwt
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from topup_proj import settings
from .models import CustomUser


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        token = request.headers.get('Authorization')
        if token is None:
            return None

        bearer_token = token.split(' ')
        if len(bearer_token) != 2:
            raise AuthenticationFailed('Invalid Bearer token')

        token_type, jwt_token = bearer_token
        if token_type != "Bearer":
            raise AuthenticationFailed("'Bearer' prefix should be used")

        try:
            user_payload = jwt.decode(jwt_token, settings.SECRET_KEY, "HS256")
        except (jwt.exceptions.InvalidSignatureError,
                jwt.ExpiredSignatureError, jwt.exceptions.DecodeError) as e:
            raise AuthenticationFailed('Invalid Authentication token')
        else:
            user_id = user_payload.get('user_id')
            try:
                user = CustomUser.objects.get(id=int(user_id))
            except CustomUser.DoesNotExist:
                raise AuthenticationFailed('Invalid user token')
            else:
                return user, token
