from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from drf_spectacular.types import OpenApiTypes
from communication.serializers import ChatGroupSerializer, ChatMessageSerializer

_COURSE_CODE_PARAM = OpenApiParameter(
    name="course_code",
    location=OpenApiParameter.PATH,
    description="The unique code of the course (e.g. CS301).",
    required=True,
    type=OpenApiTypes.STR,
)

chat_group_list_schema = extend_schema(
    summary="List my course chat groups",
    description="Returns all course chat groups that the authenticated user belongs to. Accessible by any authenticated user.",
    responses={
        200: ChatGroupSerializer(many=True),
        401: OpenApiResponse(description="Authentication credentials were not provided."),
    },
    tags=["Chat"],
)

chat_message_list_schema = extend_schema(
    summary="List messages for a course chat group",
    description="Returns paginated chat messages (newest first) for the given course's chat group. Only group members can access.",
    parameters=[_COURSE_CODE_PARAM],
    responses={
        200: ChatMessageSerializer(many=True),
        401: OpenApiResponse(description="Authentication credentials were not provided."),
        403: OpenApiResponse(description="Forbidden. Not a member of this chat group."),
        404: OpenApiResponse(description="Course or chat group not found."),
    },
    tags=["Chat"],
)


def add_websocket_paths(result, generator, **kwargs):
    """
    Custom post-processing hook for drf-spectacular to document WebSocket paths.
    """
    result['paths']['/ws/chat/{course_code}/'] = {
        'get': {
            'operationId': 'chat_websocket_connect',
            'summary': 'Connect to Real-Time Course Chat WebSocket',
            'description': (
                "Establishes a WebSocket connection for real-time course chat.\n\n"
                "**Connection URL:** `ws://<host>/ws/chat/{course_code}/?token=<JWT_ACCESS_TOKEN>`\n\n"
                "**Handshake Protocol Upgrade Handled via Django Channels:**\n"
                "- Query parameter `token` is required to authenticate.\n"
                "- Closes connection with custom close code `4001` if token is missing/invalid.\n"
                "- Closes connection with custom close code `4004` if the course/chat group doesn't exist.\n"
                "- Closes connection with custom close code `4003` if the user is not a member of the course.\n\n"
                "**Messaging Protocol:**\n"
                "- Send message format: `{\"content\": \"message text\"}`\n"
                "- Server broadcast format: Serialized `ChatMessage` object."
            ),
            'tags': ['Chat'],
            'parameters': [
                {
                    'name': 'course_code',
                    'in': 'path',
                    'required': True,
                    'schema': {'type': 'string'},
                    'description': 'The code of the course (e.g., cs101).'
                },
                {
                    'name': 'token',
                    'in': 'query',
                    'required': True,
                    'schema': {'type': 'string'},
                    'description': 'JWT Access Token used for authentication.'
                }
            ],
            'responses': {
                '101': {
                    'description': 'Websocket Protocol Handshake Upgrade successful.'
                },
                '401': {
                    'description': 'Unauthorized / Invalid Token (closes connection with code 4001).'
                },
                '403': {
                    'description': 'Forbidden / Not Enrolled in Course (closes connection with code 4003).'
                },
                '404': {
                    'description': 'Not Found / Course Chat Group does not exist (closes connection with code 4004).'
                }
            }
        }
    }
    return result

