# accounts/serializers_jwt.py
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class RoleTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom TokenObtainPairSerializer that adds role and names to JWT claims."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims (which SimpleJWT automatically copies to the access token)
        token["role"] = user.role
        token["first_name"] = user.first_name
        token["last_name"] = user.last_name
        return token
