# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class GateEntry(Document):

    def validate(self):
        self.validate_duplicate_vehicle()
        self.validate_items_against_po()
        self.set_status()

    def validate_duplicate_vehicle(self):
        """Prevent duplicate open Gate Entries for same vehicle"""
        if self.vehicle_number and self.status == "Open":
            existing = frappe.db.get_value(
                "Gate Entry",
                {
                    "vehicle_number": self.vehicle_number,
                    "status": "Open",
                    "name": ["!=", self.name],
                    "docstatus": ["!=", 2]
                },
                "name"
            )
            if existing:
                frappe.throw(
                    _("An open Gate Entry {0} already exists for Vehicle {1}. "
                      "Please close the existing entry first.").format(existing, self.vehicle_number)
                )

    def validate_items_against_po(self):
        """Check that items and quantities don't exceed PO"""
        if not self.purchase_order:
            return

        po_items = {}
        po_doc = frappe.get_doc("Purchase Order", self.purchase_order)
        for item in po_doc.items:
            key = item.item_code
            po_items[key] = po_items.get(key, 0) + item.qty

        for row in self.items:
            po_qty = po_items.get(row.item_code, 0)
            if row.received_qty > po_qty:
                frappe.msgprint(
                    _("Row {0}: Received Qty {1} for Item {2} exceeds PO Qty {3}. "
                      "Please verify before submitting.").format(
                        row.idx, row.received_qty, row.item_code, po_qty
                    ),
                    indicator="orange",
                    title=_("Quantity Warning")
                )

    def set_status(self):
        """Auto-set status based on time_in/time_out"""
        if self.time_in and not self.time_out:
            self.status = "Open"
        elif self.time_in and self.time_out:
            self.status = "Closed"

    def before_submit(self):
        """Validations before submit"""
        if not self.time_in:
            frappe.throw(_("Time In is mandatory before submitting Gate Entry."))
        if not self.vehicle_number:
            frappe.throw(_("Vehicle Number is mandatory before submitting Gate Entry."))
        if not self.items:
            frappe.throw(_("Please add at least one item before submitting Gate Entry."))

    def on_submit(self):
        frappe.msgprint(
            _("Gate Entry {0} submitted successfully. "
              "Warehouse team can now create Purchase Receipt.").format(self.name),
            indicator="green",
            title=_("Gate Entry Submitted")
        )

    def on_cancel(self):
        """Check if linked PR exists"""
        pr = frappe.db.get_value(
            "Purchase Receipt",
            {"custom_gate_entry": self.name, "docstatus": ["!=", 2]},
            "name"
        )
        if pr:
            frappe.throw(
                _("Cannot cancel Gate Entry {0} as Purchase Receipt {1} is linked. "
                  "Please cancel the Purchase Receipt first.").format(self.name, pr)
            )


@frappe.whitelist()
def fetch_po_details(purchase_order):
    """Fetch PO details for Gate Entry form - called by client script"""
    if not purchase_order:
        return {}

    po = frappe.get_doc("Purchase Order", purchase_order)

    items = []
    for item in po.items:
        items.append({
            "item_code": item.item_code,
            "item_name": item.item_name,
            "po_qty": item.qty,
            "received_qty": item.qty,  # Default to PO qty, guard can adjust
            "uom": item.uom,
            "description": item.description,
        })

    return {
        "supplier": po.supplier,
        "supplier_name": po.supplier_name,
        "items": items,
    }


@frappe.whitelist()
def make_purchase_receipt(gate_entry_name):
    """Create a Purchase Receipt from Gate Entry"""
    ge = frappe.get_doc("Gate Entry", gate_entry_name)

    if ge.docstatus != 1:
        frappe.throw(_("Gate Entry must be submitted before creating Purchase Receipt."))

    # Check if PR already exists
    existing_pr = frappe.db.get_value(
        "Purchase Receipt",
        {"custom_gate_entry": gate_entry_name, "docstatus": ["!=", 2]},
        "name"
    )
    if existing_pr:
        frappe.throw(
            _("Purchase Receipt {0} already exists for this Gate Entry.").format(existing_pr)
        )

    pr = frappe.new_doc("Purchase Receipt")
    pr.supplier = ge.supplier
    pr.posting_date = frappe.utils.today()
    pr.purchase_order = ge.purchase_order
    pr.custom_gate_entry = gate_entry_name
    pr.custom_vehicle_number = ge.vehicle_number
    pr.custom_driver_name = ge.driver_name
    pr.custom_lr_number = ge.lr_number
    pr.custom_gate_in_time = ge.time_in
    pr.custom_gate_out_time = ge.time_out

    for item in ge.items:
        pr.append("items", {
            "item_code": item.item_code,
            "item_name": item.item_name,
            "qty": item.received_qty,
            "uom": item.uom,
            "purchase_order": ge.purchase_order,
            "warehouse": frappe.db.get_single_value("Buying Settings", "purchase_order_required") or "",
        })

    return pr.as_dict()
