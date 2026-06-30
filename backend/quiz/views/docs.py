from drf_spectacular.utils import extend_schema, OpenApiResponse
from quiz.serializers.v2 import QuizSubmissionDetailSerializerV2

submission_detail_schema = extend_schema(
    tags=["quiz-v2"],
    summary="Get detailed student submission with questions and answers",
    description="Allows a faculty member or administrator to retrieve a specific student's quiz submission along with all the quiz questions and the student's corresponding answers.",
    responses={
        200: QuizSubmissionDetailSerializerV2,
        403: OpenApiResponse(description="Permission denied. Only faculty or admin enrolled in the course can access."),
        404: OpenApiResponse(description="Submission or quiz not found."),
    },
)
