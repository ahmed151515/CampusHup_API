---
name: campushup-style-guard
description: Enforce CampusHup API coding standards for Django/DRF projects. Covers Fat-Model/Thin-View architecture, V1-V2 extension pattern, action-based permissions with match, get_serializer_class with match, docs.py separation, router-only URLs, common/ decoupling, and OpenAPI contracts. Use when writing, reviewing, or refactoring any view, model, service, serializer, URL config, or permission in the CampusHup backend.
---

# campushup-style-guard

You are enforcing the CampusHup API coding standards. Apply these rules whenever writing, editing, or reviewing code in this Django/DRF backend.

---

## Rule 1: Fat Models, Thin Views (Domain Logic Placement)

**Where logic lives:**

| Type of Logic | Belongs In |
|---|---|
| DB queries, counting, aggregation | `Model` method |
| Multi-step orchestration across models | `services/` module |
| HTTP concerns (request/response) | `View` only |
| Shared logic used by 2+ apps | `common/` package |

**Enforcement:**
- If a view method contains a DB query beyond `self.get_object()` or `self.get_queryset()`, extract it to the model or a service.
- If a private helper (`_count_something`, `_build_something`) lives in a view class, ask: "Does this touch the DB or domain logic?" — if yes, move it to the model.
- Never write `from {app}.models import ...` inside another app's view method body (inline import smell). Move the import to module level or extract to a service.

**Good:**
```python
# accounts/models.py
class StudentProfile(models.Model):
    def graduation_audit(self) -> dict:
        from courses.models import CourseSlot, Enrollment  # OK: deferred circular import
        ...
```

**Bad:**
```python
# accounts/views/student.py
def my_graduation_audit(self, request):
    from courses.models import CourseSlot, Enrollment   # BAD: inline logic in view
    all_required = CourseSlot.objects.filter(...).count()
```

---

## Rule 2: V1 → V2 Extension Pattern (Open/Closed Principle)

**Never modify a V1 ViewSet.** V2 is a strict subclass that only adds or overrides.

```python
# CORRECT
class CourseViewSetV2(CourseViewSet):   # inherits ALL v1 behavior
    serializer_class = CourseSerializerV2

    def get_permissions(self): ...

    @action(...)
    def eligible_courses(self, request): ...

# WRONG
class CourseViewSet(ModelViewSet):      # never touch v1 for v2 features
    def new_v2_thing(self): ...
```

**URL structure (never change):**
```
config/urls.py
  /api/v1/ → config/router/v1.py
  /api/v2/ → config/router/v2.py

{app}/urls/
  urls_v1.py   ← v1 router registration
  urls_v2.py   ← v2 router registration
```

---

## Rule 3: Action-Based Permissions with `match`

**Never use per-action `permission_classes=[...]` decorators.
Never write inline role checks in a view body.**

The only correct pattern:

```python
class StudentViewSetV2(StudentViewSet):
    def get_permissions(self):
        match self.action:
            case "refresh_gpa" | "assign_curriculum":
                perms = [IsAdmin]
            case "my_curriculum" | "my_eligible_courses" | "my_graduation_audit":
                perms = [IsStudent]
            case _:
                perms = self.permission_classes
        return [p() for p in perms] if isinstance(perms[0], type) else perms
```

**Banned:**
```python
# BANNED
@action(detail=False, permission_classes=[IsAdmin])   # per-action decorator

# BANNED
if request.user.role != "student":
    return Response({"detail": "..."}, status=403)

# BANNED
if getattr(user, "role", None) != "student" or not hasattr(user, "student_profile"):
    ...
```

---

## Rule 4: `common/` as the Cross-App Decoupling Layer

A module belongs in `common/` **if imported by 2 or more Django apps.**

```
common/
├── __init__.py
├── eligibility.py          # used by accounts, courses, chatbot
├── formatters.py           # used by accounts, courses, chatbot
└── permissions/
    ├── __init__.py         # barrel export — always update __all__
    ├── IsAdmin.py
    ├── IsStudent.py
    ├── IsAdminOrStudent.py
    ├── IsFacultyOrAdmin.py
    ├── IsFacultyOfCourse.py
    ├── IsEnroll.py
    └── DenyAll.py
```

Rules:
- Every permission class → `common/permissions/` as its own file.
- `common/permissions/__init__.py` must export every class in `__all__`.
- App-internal services (one app only) stay inside that app's `services/`.
- If a function moves to `common/`, leave a shim in the original location for backward compat (re-export only).

---

## Rule 5: Permission Classes — One Class, One Rule

```python
# common/permissions/IsStudent.py
from rest_framework.permissions import BasePermission

class IsStudent(BasePermission):
    message = "Only students can access this endpoint."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "student"
            and hasattr(request.user, "student_profile")
        )
```

Each class:
1. Lives in its own file under `common/permissions/`
2. Checks exactly one logical condition
3. Sets a human-readable `message`

---

## Rule 6: OpenAPI Schema Contracts (drf-spectacular)

Every `@action` must have a matching `@extend_schema`. Minimum:

```python
@extend_schema(
    tags=["Students V2"],           # one tag per versioned resource
    summary="Short imperative phrase",
    description="Full sentence.",
    request=...,                     # required if POST/PATCH
    responses={
        200: ...,
        400: OpenApiResponse(description="..."),
        403: OpenApiResponse(description="..."),
        404: OpenApiResponse(description="..."),
    },
)
```

Use `inline_serializer` for one-off bodies that don't need a full serializer class.

**Docs live in a separate file — see Rule 9.**

---

## Rule 7: Clean Code Micro-Patterns

| Pattern | Rule |
|---|---|
| CQS | A method either returns OR mutates — never both |
| Private helpers | Prefix with `_` (`_completed_course_codes`, `_assert_has_curriculum`) |
| No wrapper functions | If a private fn is a pure pass-through, delete it, call original directly |
| Imports | All at module top. Inline imports only for deferred circular imports in model methods |
| Type hints | Required on all service/model public methods |

---

## Rule 8: Testing Standards

- **Runner:** `uv run pytest` only (never `python manage.py test`)
- **No excessive mocking:** Use real DB transactions
- **Test location:** `{app}/tests/`
- **Naming:** `tests_v2_task{N}_{description}.py` for versioned features
- **Gate:** All 617 tests must pass. A failing test is a hard blocker.

---

## Rule 9: Swagger Docs in a Dedicated `docs.py` File

All `@extend_schema` / `@extend_schema_view` decorators live in a dedicated
`docs.py` file inside the app's `views/` directory. The view file stays clean
of schema noise.

**File layout:**
```
{app}/views/
├── docs.py          ← ALL @extend_schema decorators for this app's views
├── student.py       ← view logic only, no @extend_schema
└── faculty.py       ← view logic only, no @extend_schema
```

**Pattern:**
```python
# accounts/views/docs.py
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse, inline_serializer
from rest_framework import serializers

student_refresh_gpa_schema = extend_schema(
    tags=["Students V2"],
    summary="Refresh student GPA",
    description="Recalculates the student's weighted GPA and returns the updated value.",
    request=None,
    responses={
        200: inline_serializer(
            name="GPAResponse",
            fields={"gpa": serializers.CharField()},
        ),
        403: OpenApiResponse(description="Permission denied."),
        404: OpenApiResponse(description="Student not found."),
    },
)

# accounts/views/student.py
from .docs import student_refresh_gpa_schema

class StudentViewSetV2(StudentViewSet):

    @student_refresh_gpa_schema          # ← schema imported, not defined here
    @action(detail=True, methods=["post"], url_path="refresh-gpa")
    def refresh_gpa(self, request, college_id=None):
        ...
```

**Banned:**
```python
# BANNED: schema defined inline inside the view file
class StudentViewSetV2(StudentViewSet):
    @extend_schema(
        tags=["Students V2"],
        summary="...",
        ...
    )
    @action(...)
    def refresh_gpa(self, request): ...
```

---

## Rule 10: URL Registration via Routers Only

All viewsets must be registered through DRF routers. Manual `path()` /
`re_path()` definitions for viewset endpoints are banned.

**Correct pattern:**
```python
# {app}/urls/urls_v2.py
from rest_framework.routers import DefaultRouter
from accounts.views.student import StudentViewSetV2

router = DefaultRouter()
router.register(r"students", StudentViewSetV2, basename="student")

urlpatterns = router.urls

# config/router/v2.py  — aggregates all app routers
from django.urls import include, path

urlpatterns = [
    path("", include("accounts.urls.urls_v2")),
    path("", include("courses.urls.urls_v2")),
    ...
]
```

**Banned:**
```python
# BANNED: manual path() for a viewset action
urlpatterns = [
    path("students/me/curriculum/", student_view, name="my-curriculum"),
]

# BANNED: path() inside config/urls.py pointing directly to a view
path("api/v2/students/<str:pk>/refresh-gpa/", refresh_gpa_view),
```

Function-based views (e.g. `chatbot/views.py`) that are **not** viewsets may
use `path()` inside their app's `urls_v{N}.py`. This is the only exception.

---

## Rule 11: Action-Based Serializer Selection with `match`

Just as `get_permissions()` uses `match self.action:`, serializer selection
follows the same pattern via `get_serializer_class()`. Never hardcode
`serializer_class` when different actions need different shapes.

**Correct pattern:**
```python
class StudentViewSetV2(StudentViewSet):

    def get_serializer_class(self):
        match self.action:
            case "list" | "retrieve":
                return StudentSerializer
            case "assign_curriculum":
                return AssignCurriculumSerializer
            case "refresh_gpa":
                return None   # POST with no body — use inline_serializer in docs
            case _:
                return super().get_serializer_class()
```

**Rules:**
- Use `get_serializer_class()` + `match self.action:` whenever a viewset has
  2+ actions that require different serializers.
- The serializer returned must match the permission level of that action: an
  admin-only action must never return a student-facing serializer that leaks
  sensitive fields.
- `serializer_class = SomeSerializer` at class level is only acceptable when
  **all** actions share the exact same serializer shape.

**Banned:**
```python
# BANNED: switch inside the action method body
def my_action(self, request):
    if request.user.role == "admin":
        serializer = AdminSerializer(data=request.data)
    else:
        serializer = StudentSerializer(data=request.data)

# BANNED: hardcoded per-action serializer_class override without get_serializer_class
@action(detail=False, serializer_class=SomeSerializer)
def my_action(self, request): ...
```

---

## Self-Check Before Delivering Code

- [ ] View method has a DB query beyond `get_object()`? → Move to model/service
- [ ] `permission_classes=[...]` on an `@action`? → Move to `get_permissions()`
- [ ] `if user.role != ...` in a view body? → Replace with permission class
- [ ] Helper used by 2+ apps? → Move to `common/`
- [ ] New permission class not in `common/permissions/`? → Move it
- [ ] `common/permissions/__init__.py` exports new class? → Add to `__all__`
- [ ] `@extend_schema` defined inline in the view file? → Move to `{app}/views/docs.py`
- [ ] Every action's schema has `tags`, `summary`, `responses`? → Add if missing
- [ ] URL registered via `path()` for a viewset action? → Use a router instead
- [ ] Viewset has 2+ actions needing different serializers without `get_serializer_class()`? → Add it
- [ ] Serializer returned by an action matches the permission level of that action? → Verify
- [ ] Wrapper function that just calls another function? → Delete it
- [ ] `uv run pytest` passes? → Run it
