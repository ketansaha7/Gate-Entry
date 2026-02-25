from . import __version__ as app_version

app_name = "gate_entry"
app_title = "Gate Entry"
app_publisher = "Your Company"
app_description = "Gate Entry Management for ERPNext"
app_icon = "octicon octicon-shield"
app_color = "blue"
app_email = "admin@yourcompany.com"
app_license = "MIT"

# DocTypes
fixtures = [
    {
        "dt": "Custom Field",
        "filters": [["module", "in", ["Gate Entry"]]]
    }
]

# Include JS/CSS files in desk
app_include_js = []
app_include_css = []

# Web assets
web_include_js = []
web_include_css = []

# Document Events
doc_events = {
    "Gate Entry": {
        "on_submit": "gate_entry.gate_entry.doctype.gate_entry.gate_entry.on_submit",
        "on_cancel": "gate_entry.gate_entry.doctype.gate_entry.gate_entry.on_cancel",
    }
}

# Scheduled Tasks
scheduler_events = {}

# Override doctype
override_doctype_class = {}

# Permissions
permission_query_conditions = {}
has_permission = {}
