# accounts/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSerializer

# Google ID 토큰 검증용
from google.oauth2 import id_token
from google.auth.transport import requests as grequests
from django.conf import settings
from .models import CustomUser


# 회원가입
class RegisterView(APIView):
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 로그인(이메일/비번 → JWT)
class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        user = authenticate(request, email=email, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_200_OK)
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# 구글 로그인/회원가입 (ID 토큰 → 검증 → 우리 JWT 발급)
class GoogleLoginView(APIView):
    def post(self, request):
        token = request.data.get("id_token")
        if not token:
            return Response({"error": "id_token required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Google ID 토큰 검증 (audience는 반드시 내 CLIENT_ID)
            idinfo = id_token.verify_oauth2_token(
                token,
                grequests.Request(),
                settings.GOOGLE_CLIENT_ID
            )

            # 기본 보안 검증
            if idinfo.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
                return Response({"error": "Invalid issuer"}, status=status.HTTP_401_UNAUTHORIZED)
            if not idinfo.get("email_verified"):
                return Response({"error": "Email not verified"}, status=status.HTTP_401_UNAUTHORIZED)

            email = idinfo["email"]

            # 있으면 로그인, 없으면 자동 회원가입
            user, _ = CustomUser.objects.get_or_create(email=email)

            refresh = RefreshToken.for_user(user)
            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "email": email
            }, status=status.HTTP_200_OK)

        except Exception:
            return Response({"error": "Invalid Google token"}, status=status.HTTP_401_UNAUTHORIZED)

from rest_framework.permissions import IsAuthenticated

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "email": request.user.email,
        })
