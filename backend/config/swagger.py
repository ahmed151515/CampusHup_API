from drf_spectacular.generators import SchemaGenerator
import drf_spectacular.generators as generators

def get_whats_new(path, method):
    path_lower = path.lower()
    method_lower = method.lower()
    
    if "refresh-gpa" in path_lower:
        return "New action to manually recalculate and update a student's GPA dynamically based on their completed courses."
    elif "add-prerequisite" in path_lower:
        return "New action to assign a prerequisite course dependency to this course."
    elif "remove-prerequisite" in path_lower:
        return "New action to remove a prerequisite course dependency from this course."
    elif "prerequisites" in path_lower:
        return "New action to retrieve the list of prerequisite courses for this course."
    elif "courses" in path_lower:
        if method_lower == "get":
            return "Returns course data including a detailed list of prerequisites."
        elif method_lower == "post":
            return "Creates a course with case-insensitive/normalized code validation."
        elif method_lower in ("put", "patch"):
            return "Updates course details with support for prerequisites field."
    elif "enrollments" in path_lower:
        if method_lower == "post":
            return "Enforces a prerequisite gate check, blocking students who haven't passed the prerequisite courses."
        else:
            return "Resource-oriented enrollment management endpoint (moved out of nesting under courses)."
    elif "students" in path_lower:
        return "Includes GPA and other details with v2 support."
    return None

def has_v2_equivalent(path, result):
    # Standard replacement
    v2_path = path.replace("/api/v1/", "/api/v2/")
    if v2_path in result:
        return True
    
    # Special case for students (v1 had accounts/ prefix, v2 does not)
    if "/api/v1/accounts/students" in path:
        v2_path_student = path.replace("/api/v1/accounts/students", "/api/v2/students")
        if v2_path_student in result:
            return True
            
    return False

class AllVersionsSchemaGenerator(SchemaGenerator):
    def parse(self, input_request, public):
        # Temporarily disable version filtering in drf-spectacular by mocking operation_matches_version to always return True
        original_matches = generators.operation_matches_version
        generators.operation_matches_version = lambda view, requested_version: True
        try:
            # Pre-pass to map all endpoints to their Django app names if they are v2 endpoints
            self._initialise_endpoints()
            path_view_map = {}
            for path, path_regex, method, callback in self.endpoints:
                view = self.create_view(callback, method)
                coerced_path = self.coerce_path(path, method, view)
                
                # Check if it is a v2 endpoint path
                if "/api/v2/" in coerced_path or coerced_path.startswith("api/v2/"):
                    app_name = view.__class__.__module__.split('.')[0]
                    path_view_map[(coerced_path, method.lower())] = app_name

            result = super().parse(input_request, public)
            
            # Post-process the parsed result to rewrite tags, apply deprecations, and add "What's New" descriptions
            for path, methods in result.items():
                is_v1 = "/api/v1/" in path
                is_v2 = "/api/v2/" in path
                
                for method, operation in methods.items():
                    # 1. Deprecate v1 if its specific v2 equivalent exists
                    if is_v1 and has_v2_equivalent(path, result):
                        operation['deprecated'] = True
                        
                    # 2. Tag and document v2 endpoints
                    if is_v2:
                        operation['deprecated'] = False
                        
                        summary = operation.get('summary', '')
                        if summary and "(v1)" in summary:
                            operation['summary'] = summary.replace("(v1)", "(v2)")
                            
                        app_name = path_view_map.get((path, method)) or path_view_map.get((path.lstrip('/'), method))
                        if app_name:
                            if app_name == "accounts":
                                app_name = "students"
                            operation['tags'] = [f"{app_name} / v2"]
                            
                        desc = operation.get('description', '')
                        if desc:
                            for prefix in (
                                "DEPRECATED: A newer version of this endpoint is available in v2. ",
                                "DEPRECATED: A newer version of this endpoint is available in v2.",
                            ):
                                if desc.startswith(prefix):
                                    desc = desc[len(prefix):]
                                    break
                            operation['description'] = desc
                            
                        whats_new = get_whats_new(path, method)
                        if whats_new:
                            desc = operation.get('description', '')
                            if desc:
                                operation['description'] = f"{desc}\n\n**What's New in V2:**\n{whats_new}"
                            else:
                                operation['description'] = f"**What's New in V2:**\n{whats_new}"
            
            return result
        finally:
            generators.operation_matches_version = original_matches
