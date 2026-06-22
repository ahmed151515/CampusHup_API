from drf_spectacular.generators import SchemaGenerator
import drf_spectacular.generators as generators
import re

WHATS_NEW = {
    "refresh-gpa": {"*": "New action to manually recalculate and update a student's GPA dynamically based on their completed courses."},
    "add-prerequisite": {"*": "New action to assign a prerequisite course dependency to this course."},
    "remove-prerequisite": {"*": "New action to remove a prerequisite course dependency from this course."},
    "prerequisites": {"*": "New action to retrieve the list of prerequisite courses for this course."},
    "courses": {
        "get": "Returns course data including a detailed list of prerequisites.",
        "post": "Creates a course with case-insensitive/normalized code validation.",
        "put": "Updates course details with support for prerequisites field.",
        "patch": "Updates course details with support for prerequisites field.",
    },
    "enrollments": {
        "post": "Enforces a prerequisite gate check, blocking students who haven't passed the prerequisite courses.",
        "*": "Resource-oriented enrollment management endpoint (moved out of nesting under courses).",
    },
    "students": {"*": "Includes GPA and other details with v2 support."},
}


def extract_version(path):
    match = re.search(r'/api/(v\d+)/', path)
    return match.group(1) if match else None


def get_whats_new(path, method):
    path_lower = path.lower()
    method_lower = method.lower()
    for keyword, notes in WHATS_NEW.items():
        if keyword in path_lower:
            return notes.get(method_lower) or notes.get("*")
    return None


def _display_name(app_name: str) -> str:
    return "students" if app_name.lower() == "accounts" else app_name


class AllVersionsSchemaGenerator(SchemaGenerator):
    def parse(self, input_request, public):
        original_matches = generators.operation_matches_version
        generators.operation_matches_version = lambda view, requested_version: True
        try:
            path_view_map = self._build_path_view_map()
            schema = super().parse(input_request, public)
            v1_to_v2_map = self._build_version_equivalence_map(schema)

            for path, methods in schema.items():
                version = extract_version(path)
                for method, operation in methods.items():
                    self._apply_deprecation(operation, path, version, v1_to_v2_map, schema)
                    self._apply_tags(operation, path, method, version, path_view_map)
                    self._apply_whats_new(operation, path, method, version)

            return schema
        finally:
            generators.operation_matches_version = original_matches

    def _build_path_view_map(self):
        self._initialise_endpoints()
        path_view_map = {}
        for path, path_regex, method, callback in self.endpoints:
            view = self.create_view(callback, method)
            coerced_path = self.coerce_path(path, method, view)
            version = extract_version(coerced_path)
            if version and version != "v1":
                app_name = view.__class__.__module__.split(".")[0]
                path_view_map[(coerced_path, method.lower())] = app_name
        return path_view_map

    def _build_version_equivalence_map(self, schema):
        v1_paths = [p for p in schema if extract_version(p) == "v1"]
        v2_paths = [p for p in schema if extract_version(p) not in (None, "v1")]
        
        v1_to_v2_map = {}
        for v1_p in v1_paths:
            v1_tail = v1_p.split("/api/v1/")[-1]
            for v2_p in v2_paths:
                v2_tail = re.split(r'/api/v\d+/', v2_p)[-1]
                v1_segments = [s for s in v1_tail.strip('/').split('/') if s]
                v2_segments = [s for s in v2_tail.strip('/').split('/') if s]
                len_min = min(len(v1_segments), len(v2_segments))
                if len_min > 0 and v1_segments[-len_min:] == v2_segments[-len_min:]:
                    v1_to_v2_map[v1_p] = v2_p
                    break
        return v1_to_v2_map

    def _apply_deprecation(self, operation, path, version, v1_to_v2_map, schema):
        if version == "v1":
            if path in v1_to_v2_map and v1_to_v2_map[path] in schema:
                operation["deprecated"] = True

    def _apply_tags(self, operation, path, method, version, path_view_map):
        if not version or version == "v1":
            return

        if "tags" in operation and operation["tags"]:
            new_tags = []
            for tag in operation["tags"]:
                tag_clean = tag.strip().replace(f" /{version}", "").replace(f"/{version}", "")
                new_tags.append(f"{_display_name(tag_clean)} / {version}")
            operation["tags"] = new_tags
        else:
            app_name = path_view_map.get((path, method)) or path_view_map.get((path.lstrip("/"), method))
            if app_name:
                operation["tags"] = [f"{_display_name(app_name)} / {version}"]

    def _apply_whats_new(self, operation, path, method, version):
        if not version or version == "v1":
            return
            
        summary = operation.get("summary", "")
        if summary and "(v1)" in summary:
            operation["summary"] = summary.replace("(v1)", f"({version})")

        desc = operation.get("description", "")
        if desc:
            operation["description"] = re.sub(r'^DEPRECATED: A newer version.*?is available in v\d+\. ?', '', desc)

        whats_new = get_whats_new(path, method)
        if whats_new:
            desc = operation.get("description", "")
            if desc:
                operation["description"] = f"{desc}\n\n**What's New in {version.upper()}:**\n{whats_new}"
            else:
                operation["description"] = f"**What's New in {version.upper()}:**\n{whats_new}"
