import frappe


def after_install():
    """Run after app installation"""
    create_roles()
    create_print_format()
    frappe.db.commit()
    print("✅ Gate Entry App installed successfully!")


def create_roles():
    """Create custom roles for Gate Entry"""
    roles = [
        {
            "role_name": "Gate Entry Operator",
            "desk_access": 1,
            "home_page": "",
        },
        {
            "role_name": "Gate Entry Manager",
            "desk_access": 1,
            "home_page": "",
        }
    ]

    for role_data in roles:
        if not frappe.db.exists("Role", role_data["role_name"]):
            role = frappe.new_doc("Role")
            role.role_name = role_data["role_name"]
            role.desk_access = role_data["desk_access"]
            role.save(ignore_permissions=True)
            print(f"  Created role: {role_data['role_name']}")
        else:
            print(f"  Role already exists: {role_data['role_name']}")


def create_print_format():
    """Create a default print format for Gate Pass"""
    if frappe.db.exists("Print Format", "Gate Pass"):
        print("  Print Format 'Gate Pass' already exists, skipping.")
        return

    pf = frappe.new_doc("Print Format")
    pf.name = "Gate Pass"
    pf.doc_type = "Gate Entry"
    pf.module = "Gate Entry"
    pf.standard = "No"
    pf.html = GATE_PASS_HTML
    pf.save(ignore_permissions=True)
    print("  Created Print Format: Gate Pass")


GATE_PASS_HTML = """
<div style="font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px;">

  <!-- Header -->
  <div style="text-align: center; border-bottom: 3px solid #2c3e50; padding-bottom: 15px; margin-bottom: 20px;">
    <h1 style="color: #2c3e50; margin: 0; font-size: 28px;">GATE PASS</h1>
    <h3 style="color: #7f8c8d; margin: 5px 0;">{{ doc.company }}</h3>
    <p style="margin: 5px 0; color: #555;">
        Date: <strong>{{ doc.posting_date }}</strong> &nbsp;|&nbsp;
        Gate Entry No: <strong>{{ doc.name }}</strong>
    </p>
  </div>

  <!-- Status Badge -->
  <div style="text-align: right; margin-bottom: 15px;">
    <span style="background: {% if doc.status == 'Open' %}#3498db{% elif doc.status == 'Closed' %}#27ae60{% else %}#e74c3c{% endif %};
                 color: white; padding: 5px 15px; border-radius: 20px; font-weight: bold;">
      {{ doc.status }}
    </span>
    <span style="background: #f39c12; color: white; padding: 5px 15px; border-radius: 20px; font-weight: bold; margin-left: 5px;">
      {{ doc.entry_type }}
    </span>
  </div>

  <!-- Main Info Grid -->
  <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px;">
    <tr>
      <td style="width: 50%; padding: 0 10px 0 0; vertical-align: top;">
        <table style="width: 100%; border: 1px solid #ddd; border-radius: 5px; padding: 10px;">
          <tr><td colspan="2" style="font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding: 5px 8px; background: #ecf0f1;">Supplier Information</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Supplier:</td><td style="padding: 5px 8px; font-weight: bold;">{{ doc.supplier_name or doc.supplier }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Purchase Order:</td><td style="padding: 5px 8px;">{{ doc.purchase_order or "—" }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">LR Number:</td><td style="padding: 5px 8px;">{{ doc.lr_number or "—" }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">LR Date:</td><td style="padding: 5px 8px;">{{ doc.lr_date or "—" }}</td></tr>
        </table>
      </td>
      <td style="width: 50%; padding: 0 0 0 10px; vertical-align: top;">
        <table style="width: 100%; border: 1px solid #ddd; border-radius: 5px; padding: 10px;">
          <tr><td colspan="2" style="font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding: 5px 8px; background: #ecf0f1;">Vehicle & Driver</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Vehicle No:</td><td style="padding: 5px 8px; font-weight: bold; font-size: 16px;">{{ doc.vehicle_number }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Driver Name:</td><td style="padding: 5px 8px;">{{ doc.driver_name }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Driver Mobile:</td><td style="padding: 5px 8px;">{{ doc.driver_mobile or "—" }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Transporter:</td><td style="padding: 5px 8px;">{{ doc.transporter_name or "—" }}</td></tr>
          <tr><td style="padding: 5px 8px; color: #666;">Seal No:</td><td style="padding: 5px 8px;">{{ doc.seal_number or "—" }}</td></tr>
        </table>
      </td>
    </tr>
  </table>

  <!-- Timing -->
  <table style="width: 100%; border: 1px solid #ddd; border-radius: 5px; margin-bottom: 20px;">
    <tr>
      <td style="padding: 5px 8px; font-weight: bold; color: #2c3e50; background: #ecf0f1; border-bottom: 1px solid #eee;" colspan="4">Timing</td>
    </tr>
    <tr>
      <td style="padding: 8px; color: #666; width: 25%;">Time In:</td>
      <td style="padding: 8px; font-weight: bold; width: 25%;">{{ doc.time_in or "—" }}</td>
      <td style="padding: 8px; color: #666; width: 25%;">Time Out:</td>
      <td style="padding: 8px; font-weight: bold; width: 25%;">{{ doc.time_out or "—" }}</td>
    </tr>
  </table>

  <!-- Items Table -->
  <h4 style="color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 5px;">Items</h4>
  <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px;">
    <thead>
      <tr style="background: #2c3e50; color: white;">
        <th style="padding: 8px; text-align: left;">#</th>
        <th style="padding: 8px; text-align: left;">Item Code</th>
        <th style="padding: 8px; text-align: left;">Item Name</th>
        <th style="padding: 8px; text-align: right;">PO Qty</th>
        <th style="padding: 8px; text-align: right;">Received Qty</th>
        <th style="padding: 8px; text-align: center;">UOM</th>
        <th style="padding: 8px; text-align: left;">Remarks</th>
      </tr>
    </thead>
    <tbody>
      {% for item in doc.items %}
      <tr style="background: {% if loop.index is odd %}#f9f9f9{% else %}white{% endif %};">
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee;">{{ loop.index }}</td>
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee;">{{ item.item_code }}</td>
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee;">{{ item.item_name }}</td>
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee; text-align: right;">{{ item.po_qty or "—" }}</td>
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee; text-align: right; font-weight: bold;">{{ item.received_qty }}</td>
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee; text-align: center;">{{ item.uom }}</td>
        <td style="padding: 7px 8px; border-bottom: 1px solid #eee; color: #888;">{{ item.remarks or "" }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>

  <!-- Remarks & Signature -->
  <table style="width: 100%; border-collapse: collapse;">
    <tr>
      <td style="width: 60%; padding-right: 20px; vertical-align: top;">
        <strong>Remarks:</strong>
        <div style="border: 1px solid #ddd; padding: 8px; border-radius: 4px; min-height: 50px; color: #555;">
          {{ doc.remarks or "—" }}
        </div>
      </td>
      <td style="width: 40%; text-align: center; vertical-align: bottom;">
        <div style="border-top: 1px solid #333; padding-top: 5px; margin-top: 40px;">
          <strong>{{ doc.security_guard_name }}</strong><br>
          <small style="color: #888;">Security Guard Signature</small>
        </div>
      </td>
    </tr>
  </table>

  <!-- Footer -->
  <div style="text-align: center; margin-top: 20px; padding-top: 10px; border-top: 1px solid #ddd; color: #aaa; font-size: 11px;">
    Generated by ERPNext Gate Entry Module | {{ doc.name }}
  </div>
</div>
"""
