import yaml
import os
import re

# Load schema
with open("schema.yaml", "r", encoding="utf-8") as f:
    schema = yaml.safe_load(f)

endpoints = []
for path, path_item in schema.get("paths", {}).items():
    for method in path_item.keys():
        if method.lower() in ["get", "post", "put", "patch", "delete"]:
            endpoints.append((path, method.upper()))

test_dir = "api_test"
js_files = [f for f in os.listdir(test_dir) if f.endswith('.js')]

# We will try to find the exact usage in the test suite.
# Usage looks like:
# fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/`, { method: "PATCH", ... })
# or record(`GET /courses/${ctx.courseCode}/`, ...)
# Or we can look for strings like "POST /api/v1/courses/" but JS uses variables.

# Let's extract all fetch calls and the method if present, but regex across multiple lines is tricky.
# Instead, let's normalize the schema paths into a regex that matches the JS template literal.
# For example, schema path: /api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/
# We want to check if the JS file contains the URL components.

missing = []

for path, method in endpoints:
    # Build a regex to match the path string in JS
    # In JS: `/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/`
    # or `/api/v1/accounts/departments/${useDept}/`
    # We can replace {param} with `.*` to match variables like `${cc}`
    
    # We want to ensure that for THIS SPECIFIC path, THIS SPECIFIC method is used.
    # To do this reliably with text matching, we'll scan the files for blocks containing the URL pattern.
    
    # Let's convert OpenAPI path to a JS-friendly regex:
    # /api/v1/{course_code}/assignments/ -> /api/v1/[^/]+/assignments/
    # But wait, JS code usually has `/api/v1/${cc}/assignments/` or similar.
    # So we'll look for: /api/v1/.*assignments/
    
    # Convert path to regex: escape '/', replace '{...}' with '.*'
    js_regex_str = path.replace('/', r'\/')
    js_regex_str = re.sub(r'\{[^}]+\}', r'.*', js_regex_str)
    
    path_regex = re.compile(js_regex_str)
    
    found = False
    
    for js_file in js_files:
        with open(os.path.join(test_dir, js_file), "r", encoding="utf-8") as f:
            content = f.read()
            
        # We can split the content into blocks or chunks, e.g., by "fetch("
        # and see if the chunk contains the URL regex AND the method.
        fetch_blocks = content.split("fetch(")
        for block in fetch_blocks[1:]: # skip the part before the first fetch
            # The block is from `fetch(` to the next `fetch(`. This is a rough approximation.
            # A better way is to look at the next 10 lines of the fetch.
            # Let's take the first 300 characters of the block.
            chunk = block[:500]
            
            if path_regex.search(chunk):
                # Now check method
                if method == "GET":
                    # If there's no method specified, it's GET.
                    if not re.search(r'method:\s*["\'](POST|PUT|PATCH|DELETE)["\']', chunk, re.IGNORECASE):
                        found = True
                        break
                    # Sometimes they explicitly do method: "GET"
                    if re.search(r'method:\s*["\']GET["\']', chunk, re.IGNORECASE):
                        found = True
                        break
                else:
                    if re.search(rf'method:\s*["\']{method}["\']', chunk, re.IGNORECASE):
                        found = True
                        break

        if found:
            break
            
    if not found:
        missing.append((method, path))

print("--- STRICT MISSING ENDPOINTS ---")
for m, p in missing:
    print(f"{m} {p}")
print(f"Total missing: {len(missing)}")

