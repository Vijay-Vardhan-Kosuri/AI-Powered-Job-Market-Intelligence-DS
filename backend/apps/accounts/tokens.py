"""JWT token issuance helpers with explicit role claims."""
from rest_framework_simplejwt.tokens import RefreshToken


def issue_jwt_pair_for_user(user) -> dict:
    refresh = RefreshToken.for_user(user)
    refresh["role"] = user.primary_role_code
    refresh["email"] = user.email
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }
