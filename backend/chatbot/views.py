# pyrefly: ignore [missing-import]
from AI import chat_bot

from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response


@extend_schema(
    tags=["chatbot"],
    summary="Interact with AI chatbot",
    description="Sends a query to the AI chatbot and returns the response.",
    request=inline_serializer(
        name="ChatBotRequest",
        fields={
            "message": serializers.CharField(help_text="The query/message to the chatbot")
        },
    ),
    responses={
        200: inline_serializer(
            name="ChatBotResponse",
            fields={
                "response": serializers.CharField(help_text="The chatbot's reply")
            },
        )
    },
)
@api_view(["POST"])
def chat_bot_view(request):
    response = chat_bot(request.data["message"])
    return Response({"response": response})

