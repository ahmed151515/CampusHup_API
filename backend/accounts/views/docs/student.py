from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse, inline_serializer
from rest_framework import serializers
from accounts.serializers import StudentSerializer

student_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Students"],
        summary="List all active students",
        description="Returns a paginated list of all active student accounts in the system. Requires administrator privileges.",
        responses={
            200: StudentSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        },
    ),
    retrieve=extend_schema(
        tags=["Students"],
        summary="Retrieve a student profile",
        description="Returns the full profile and registration details of a single student identified by their unique college ID. Requires administrator privileges.",
        responses={
            200: StudentSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No student found with the provided college ID."),
        },
    ),
    create=extend_schema(
        tags=["Students"],
        summary="Create a new student",
        description="Creates a new student user account and associated student profile. The password is automatically generated. Requires administrator privileges.",
        request=StudentSerializer,
        responses={
            201: StudentSerializer,
            400: OpenApiResponse(description="Validation error on input fields (e.g. duplicate email, invalid department)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        },
    ),
    update=extend_schema(
        tags=["Students"],
        summary="Fully update a student profile",
        description="Replaces all editable fields of a student account and their associated student profile. Requires administrator privileges.",
        request=StudentSerializer,
        responses={
            200: StudentSerializer,
            400: OpenApiResponse(description="Validation error on input fields."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No student found with the provided college ID."),
        },
    ),
    partial_update=extend_schema(
        tags=["Students"],
        summary="Partially update a student profile",
        description="Updates one or more fields on a student account and/or their student profile. Requires administrator privileges.",
        request=StudentSerializer,
        responses={
            200: StudentSerializer,
            400: OpenApiResponse(description="Validation error on input fields."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No student found with the provided college ID."),
        },
    ),
    destroy=extend_schema(
        tags=["Students"],
        summary="Deactivate a student account",
        description="Soft-deletes a student account by setting is_active to False. Their data remains in the database. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Student account successfully deactivated."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No student found with the provided college ID."),
        },
    ),
    refresh_gpa=extend_schema(
        tags=["Students"],
        summary="Refresh student GPA",
        description="Recalculates the student's weighted GPA based on all completed enrollments and updates the student profile. Requires administrator privileges.",
        request=None,
        responses={
            200: OpenApiResponse(
                description="GPA successfully recalculated.",
                response=inline_serializer(
                    name="GPAResponse",
                    fields={"gpa": serializers.CharField(help_text="Weighted GPA value (e.g. '3.43')")},
                ),
            ),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No student found with the provided college ID."),
        },
    ),
    assign_curriculum=extend_schema(
        tags=["Students"],
        summary="Assign curriculum to student",
        description="Assigns a program curriculum to the student for graduation auditing and academic planning. Requires administrator privileges.",
        request=inline_serializer(
            name="AssignCurriculumRequest",
            fields={"curriculum": serializers.IntegerField(help_text="ID of the curriculum to assign (e.g. 1)")}
        ),
        responses={
            200: inline_serializer(
                name="AssignCurriculumResponse",
                fields={"detail": serializers.CharField(help_text="Success message")}
            ),
            400: OpenApiResponse(description="Curriculum field is required."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Student or curriculum not found."),
        }
    ),
    my_curriculum=extend_schema(
        tags=["Students"],
        summary="Get study plan for student",
        description="Returns the curriculum-defined study plan structured by levels for the authenticated student.",
        responses={
            200: inline_serializer(
                name="StudyPlanResponse",
                fields={
                    "curriculum": serializers.CharField(help_text="Name of the curriculum"),
                    "curriculum_name": serializers.CharField(help_text="Name of the curriculum"),
                    "levels": serializers.ListField(
                        child=inline_serializer(
                            name="StudyPlanLevel",
                            fields={
                                "level": serializers.IntegerField(help_text="Level number"),
                                "slots": serializers.ListField(
                                    child=inline_serializer(
                                        name="StudyPlanSlot",
                                        fields={
                                            "id": serializers.IntegerField(help_text="Slot ID"),
                                            "type": serializers.CharField(help_text="REQUIRED or ELECTIVE"),
                                            "semester": serializers.CharField(help_text="Semester number"),
                                            "course_code": serializers.CharField(help_text="Course code (e.g. cs101)", allow_null=True),
                                            "course_name": serializers.CharField(help_text="Course name", allow_null=True),
                                            "status": serializers.ChoiceField(choices=["completed", "active", "remaining"], help_text="Status of the slot for the student"),
                                        }
                                    )
                                )
                            }
                        )
                    )
                }
            ),
            400: OpenApiResponse(description="Student has no assigned curriculum."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires student role."),
        }
    ),
    my_eligible_courses=extend_schema(
        tags=["Students"],
        summary="Get eligible courses for student",
        description="Returns the list of required and elective slots the authenticated student is eligible to enroll in.",
        responses={
            200: inline_serializer(
                name="EligibleCoursesResponse",
                fields={
                    "eligible_required": serializers.ListField(child=serializers.DictField()),
                    "eligible_elective": serializers.ListField(child=serializers.DictField()),
                }
            ),
            400: OpenApiResponse(description="Student has no assigned curriculum."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires student role."),
        }
    ),
    my_graduation_audit=extend_schema(
        tags=["Students"],
        summary="Get graduation audit",
        description="Returns an audit of completed vs remaining requirements for the authenticated student's curriculum.",
        responses={
            200: inline_serializer(
                name="GraduationAuditResponse",
                fields={
                    "required_completed": serializers.IntegerField(help_text="Number of completed required slots"),
                    "required_remaining": serializers.IntegerField(help_text="Number of remaining required slots"),
                    "elective_slots_filled": serializers.IntegerField(help_text="Number of filled elective slots"),
                    "elective_slots_remaining": serializers.IntegerField(help_text="Number of remaining elective slots"),
                    "credits_completed": serializers.IntegerField(help_text="Total completed credits"),
                    "credits_remaining": serializers.IntegerField(help_text="Remaining credits needed to graduate"),
                    "gpa": serializers.CharField(help_text="Current cumulative GPA"),
                }
            ),
            400: OpenApiResponse(description="Student has no assigned curriculum."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires student role."),
        }
    )
)
