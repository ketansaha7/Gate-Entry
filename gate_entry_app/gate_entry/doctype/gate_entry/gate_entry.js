// Gate Entry Client Script
// File: gate_entry/gate_entry/doctype/gate_entry/gate_entry.js

frappe.ui.form.on('Gate Entry', {

    // ─── FORM SETUP ───────────────────────────────────────────────────────────
    setup: function(frm) {
        frm.set_query('purchase_order', function() {
            return {
                filters: {
                    docstatus: 1,
                    status: ['not in', ['Closed', 'Cancelled']]
                }
            };
        });
    },

    onload: function(frm) {
        // Set default time_in to now for new docs
        if (frm.is_new() && !frm.doc.time_in) {
            frm.set_value('time_in', frappe.datetime.now_datetime());
        }
        if (frm.is_new() && !frm.doc.posting_date) {
            frm.set_value('posting_date', frappe.datetime.get_today());
        }
    },

    refresh: function(frm) {
        frm.trigger('setup_indicators');
        frm.trigger('add_custom_buttons');
        frm.trigger('set_field_properties');
    },

    // ─── CUSTOM INDICATORS ────────────────────────────────────────────────────
    setup_indicators: function(frm) {
        if (frm.doc.docstatus === 1) {
            if (frm.doc.status === 'Open') {
                frm.page.set_indicator(__('Vehicle Inside'), 'blue');
            } else if (frm.doc.status === 'Closed') {
                frm.page.set_indicator(__('Vehicle Exited'), 'green');
            }
        }
    },

    // ─── CUSTOM BUTTONS ───────────────────────────────────────────────────────
    add_custom_buttons: function(frm) {
        // Only show on submitted docs
        if (frm.doc.docstatus !== 1) return;

        // "Record Exit Time" button for open entries
        if (frm.doc.status === 'Open' && !frm.doc.time_out) {
            frm.add_custom_button(__('Record Exit Time'), function() {
                frappe.confirm(
                    __('Are you sure you want to record the exit time for Vehicle {0}?',
                        [frm.doc.vehicle_number]),
                    function() {
                        frappe.call({
                            method: 'frappe.client.set_value',
                            args: {
                                doctype: 'Gate Entry',
                                name: frm.doc.name,
                                fieldname: {
                                    time_out: frappe.datetime.now_datetime(),
                                    status: 'Closed'
                                }
                            },
                            callback: function(r) {
                                frm.reload_doc();
                                frappe.show_alert({
                                    message: __('Exit time recorded successfully'),
                                    indicator: 'green'
                                });
                            }
                        });
                    }
                );
            }, __('Actions')).addClass('btn-success');
        }

        // "Create Purchase Receipt" button - only for Inward entries
        if (frm.doc.entry_type === 'Inward' && frm.doc.purchase_order) {
            frm.add_custom_button(__('Purchase Receipt'), function() {
                frm.trigger('create_purchase_receipt');
            }, __('Create'));
        }

        // "Print Gate Pass" button
        frm.add_custom_button(__('Print Gate Pass'), function() {
            frappe.set_route('print', 'Gate Entry', frm.doc.name);
        }, __('Actions'));
    },

    // ─── SET FIELD PROPERTIES ─────────────────────────────────────────────────
    set_field_properties: function(frm) {
        // After submit, all fields read-only (enforced by Frappe submit)
        if (frm.doc.docstatus === 1) {
            frm.disable_save();
        }
    },

    // ─── CREATE PURCHASE RECEIPT ──────────────────────────────────────────────
    create_purchase_receipt: function(frm) {
        frappe.call({
            method: 'gate_entry.gate_entry.doctype.gate_entry.gate_entry.make_purchase_receipt',
            args: { gate_entry_name: frm.doc.name },
            freeze: true,
            freeze_message: __('Creating Purchase Receipt...'),
            callback: function(r) {
                if (r.message) {
                    var doc = r.message;
                    frappe.model.with_doctype('Purchase Receipt', function() {
                        var new_doc = frappe.model.get_new_doc('Purchase Receipt');
                        // Map all fields
                        $.extend(new_doc, doc);
                        new_doc.__islocal = 1;
                        frappe.set_route('Form', 'Purchase Receipt', new_doc.name);
                    });
                }
            }
        });
    },

    // ─── FIELD TRIGGERS ───────────────────────────────────────────────────────
    purchase_order: function(frm) {
        if (!frm.doc.purchase_order) {
            frm.clear_table('items');
            frm.set_value('supplier', '');
            frm.set_value('supplier_name', '');
            frm.refresh_field('items');
            return;
        }

        // Fetch PO details and populate items
        frappe.call({
            method: 'gate_entry.gate_entry.doctype.gate_entry.gate_entry.fetch_po_details',
            args: { purchase_order: frm.doc.purchase_order },
            callback: function(r) {
                if (r.message) {
                    var data = r.message;
                    frm.set_value('supplier', data.supplier);
                    frm.set_value('supplier_name', data.supplier_name);

                    // Populate items table
                    frm.clear_table('items');
                    (data.items || []).forEach(function(item) {
                        var row = frm.add_child('items');
                        row.item_code = item.item_code;
                        row.item_name = item.item_name;
                        row.po_qty = item.po_qty;
                        row.received_qty = item.received_qty;
                        row.uom = item.uom;
                        row.description = item.description;
                    });
                    frm.refresh_field('items');

                    frappe.show_alert({
                        message: __('Items fetched from Purchase Order'),
                        indicator: 'blue'
                    });
                }
            }
        });
    },

    entry_type: function(frm) {
        // If Outward, PO is not needed
        if (frm.doc.entry_type === 'Outward') {
            frm.set_df_property('purchase_order', 'reqd', 0);
            frm.clear_table('items');
            frm.refresh_field('items');
        } else {
            frm.set_df_property('purchase_order', 'reqd', 0);
        }
    },

    time_out: function(frm) {
        if (frm.doc.time_out && frm.doc.time_in) {
            var diff = frappe.datetime.get_diff(frm.doc.time_out, frm.doc.time_in, 'minutes');
            if (diff < 0) {
                frappe.msgprint({
                    message: __('Time Out cannot be before Time In.'),
                    indicator: 'red',
                    title: __('Invalid Time')
                });
                frm.set_value('time_out', '');
            } else {
                var hours = Math.floor(diff / 60);
                var mins = diff % 60;
                frappe.show_alert({
                    message: __('Vehicle was on premises for {0} hr {1} min', [hours, mins]),
                    indicator: 'blue'
                });
            }
        }
    }
});

// ─── CHILD TABLE (ITEMS) EVENTS ───────────────────────────────────────────────
frappe.ui.form.on('Gate Entry Item', {
    received_qty: function(frm, cdt, cdn) {
        var row = locals[cdt][cdn];
        if (row.po_qty && row.received_qty > row.po_qty) {
            frappe.show_alert({
                message: __('Warning: Received Qty ({0}) exceeds PO Qty ({1}) for {2}',
                    [row.received_qty, row.po_qty, row.item_code]),
                indicator: 'orange'
            });
        }
    },

    item_code: function(frm, cdt, cdn) {
        var row = locals[cdt][cdn];
        if (row.item_code && !row.uom) {
            frappe.db.get_value('Item', row.item_code, 'stock_uom', function(r) {
                if (r && r.stock_uom) {
                    frappe.model.set_value(cdt, cdn, 'uom', r.stock_uom);
                }
            });
        }
    }
});
