from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse, inline_serializer
from rest_framework import serializers
from courses.serializers import CurriculumSerializer, CurriculumLevelSerializer, CourseSlotSerializer

curriculum_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Curriculum"],
        summary="List all curricula",
        description="Returns a list of all curricula in the system. Requires administrator privileges.",
        responses={
            200: CurriculumSerializer(many=True),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    retrieve=extend_schema(
        tags=["Curriculum"],
        summary="Retrieve a curriculum",
        description="Returns the details of a curriculum. Requires administrator privileges.",
        responses={
            200: CurriculumSerializer,
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Curriculum not found."),
        }
    ),
    create=extend_schema(
        tags=["Curriculum"],
        summary="Create a curriculum",
        description="Creates a new curriculum. Requires administrator privileges.",
        request=CurriculumSerializer,
        responses={
            201: CurriculumSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    update=extend_schema(
        tags=["Curriculum"],
        summary="Fully update a curriculum",
        description="Updates all fields of a curriculum. Requires administrator privileges.",
        request=CurriculumSerializer,
        responses={
            200: CurriculumSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Curriculum not found."),
        }
    ),
    partial_update=extend_schema(
        tags=["Curriculum"],
        summary="Partially update a curriculum",
        description="Partially updates one or more fields on a curriculum record. Requires administrator privileges.",
        request=CurriculumSerializer,
        responses={
            200: CurriculumSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Curriculum not found."),
        }
    ),
    destroy=extend_schema(
        tags=["Curriculum"],
        summary="Delete a curriculum",
        description="Permanently deletes a curriculum record. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Curriculum successfully deleted."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Curriculum not found."),
        }
    )
)

curriculum_level_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Curriculum Levels"],
        summary="List all levels under a curriculum",
        description="Returns all levels structured under the parent curriculum. Requires administrator privileges.",
        responses={
            200: CurriculumLevelSerializer(many=True),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    retrieve=extend_schema(
        tags=["Curriculum Levels"],
        summary="Retrieve a curriculum level",
        description="Returns details of a single curriculum level record. Requires administrator privileges.",
        responses={
            200: CurriculumLevelSerializer,
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Level not found."),
        }
    ),
    create=extend_schema(
        tags=["Curriculum Levels"],
        summary="Create a curriculum level",
        description="Creates a new academic level within the parent curriculum. Requires administrator privileges.",
        request=CurriculumLevelSerializer,
        responses={
            201: CurriculumLevelSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    update=extend_schema(
        tags=["Curriculum Levels"],
        summary="Fully update a curriculum level",
        description="Replaces all fields on a curriculum level record. Requires administrator privileges.",
        request=CurriculumLevelSerializer,
        responses={
            200: CurriculumLevelSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Level not found."),
        }
    ),
    partial_update=extend_schema(
        tags=["Curriculum Levels"],
        summary="Partially update a curriculum level",
        description="Partially updates fields on a curriculum level. Requires administrator privileges.",
        request=CurriculumLevelSerializer,
        responses={
            200: CurriculumLevelSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Level not found."),
        }
    ),
    destroy=extend_schema(
        tags=["Curriculum Levels"],
        summary="Delete a curriculum level",
        description="Permanently deletes a curriculum level. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Level deleted successfully."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Level not found."),
        }
    )
)

course_slot_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Course Slots"],
        summary="List all slots under a level",
        description="Returns all course slots defined under the parent curriculum level. Requires administrator privileges.",
        responses={
            200: CourseSlotSerializer(many=True),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    retrieve=extend_schema(
        tags=["Course Slots"],
        summary="Retrieve a course slot",
        description="Returns the details of a single course slot record. Requires administrator privileges.",
        responses={
            200: CourseSlotSerializer,
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Slot not found."),
        }
    ),
    create=extend_schema(
        tags=["Course Slots"],
        summary="Create a course slot",
        description="Creates a new course slot within the curriculum level. Requires administrator privileges.",
        request=CourseSlotSerializer,
        responses={
            201: CourseSlotSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    update=extend_schema(
        tags=["Course Slots"],
        summary="Fully update a course slot",
        description="Replaces all fields on a course slot record. Requires administrator privileges.",
        request=CourseSlotSerializer,
        responses={
            200: CourseSlotSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Slot not found."),
        }
    ),
    partial_update=extend_schema(
        tags=["Course Slots"],
        summary="Partially update a course slot",
        description="Partially updates fields on a course slot. Requires administrator privileges.",
        request=CourseSlotSerializer,
        responses={
            200: CourseSlotSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Slot not found."),
        }
    ),
    destroy=extend_schema(
        tags=["Course Slots"],
        summary="Delete a course slot",
        description="Permanently deletes a course slot record. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Slot successfully deleted."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Slot not found."),
        }
    ),
    add_eligible_course=extend_schema(
        tags=["Course Slots"],
        summary="Add an eligible course to a slot",
        description="Assigns a course to the eligible courses pool of the slot. Requires administrator privileges.",
        request=inline_serializer(
            name="AddEligibleCourseRequest",
            fields={"course_code": serializers.CharField(help_text="Code of course to allow in slot")}
        ),
        responses={
            200: CourseSlotSerializer,
            400: OpenApiResponse(description="course_code is required or validation error."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Slot or course not found."),
        }
    ),
    remove_eligible_course=extend_schema(
        tags=["Course Slots"],
        summary="Remove an eligible course from a slot",
        description="Removes a course from the eligible courses pool of the slot. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Course successfully removed from slot eligible pool."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Slot or course not found."),
        }
    )
)
