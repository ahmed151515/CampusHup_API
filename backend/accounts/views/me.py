from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from ..serializers import StudentSerializer, FacultySerializer, AdminSerializer, UserSerializer
from .docs.me import me_schema


@me_schema
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    if user.role == "student":
        serializer = StudentSerializer(user)
    elif user.role == "faculty":
        serializer = FacultySerializer(user)
    elif user.role == "admin":
        serializer = AdminSerializer(user)
    else:
        serializer = UserSerializer(user)

    return Response(serializer.data)
