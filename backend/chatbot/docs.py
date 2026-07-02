from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status

chat_bot_schema = extend_schema(
    tags=["Chatbot"],
    summary="Interact with AI General Chatbot",
    description="Sends a query or message to the general CampusHub AI assistant and returns its reply. Accessible to any authenticated user.",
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
        ),
        400: inline_serializer(
            name="ChatBotErrorResponse",
            fields={
                "detail": serializers.CharField(help_text="Error message detailing the bad request")
            }
        ),
        401: inline_serializer(
            name="ChatBotUnauthorizedResponse",
            fields={
                "detail": serializers.CharField(help_text="Authentication required")
            }
        )
    },
)

advisor_schema = extend_schema(
    tags=["Chatbot"],
    summary="Consult with the AI Academic Advisor",
    description="Sends a consultation query to the AI Advisor. The AI Advisor automatically receives the calling student's complete academic record (GPA, curriculum levels, completed and active courses, registration eligibility) to formulate advice. Requires student role.",
    request=inline_serializer(
        name="AdvisorRequest",
        fields={
            "message": serializers.CharField(help_text="The query/message to the academic advisor")
        },
    ),
    responses={
        200: inline_serializer(
            name="AdvisorResponse",
            fields={
                "response": serializers.CharField(help_text="The advisor's reply")
            },
        ),
        400: inline_serializer(
            name="AdvisorBadRequestResponse",
            fields={
                "detail": serializers.CharField(help_text="Message field is required.")
            }
        ),
        401: inline_serializer(
            name="AdvisorUnauthorizedResponse",
            fields={
                "detail": serializers.CharField(help_text="Authentication required")
            }
        ),
        403: inline_serializer(
            name="AdvisorForbiddenResponse",
            fields={
                "detail": serializers.CharField(help_text="Only students can consult the academic advisor.")
            }
        )
    },
)
