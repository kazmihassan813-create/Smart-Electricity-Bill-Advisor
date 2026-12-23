import streamlit as st
from modules.bill_image_reader import BillImageReader


def read_bill(image_bytes):
    reader = BillImageReader()
    extracted_text = reader.extract_text(image_bytes)
    bill_details = reader.extract_fields(extracted_text)
    return extracted_text, bill_details


def show_save_form(bill_details, manager, image_bytes=None):
    st.markdown("### Sync Scanned Bill to Other Modules")

    default_month = manager.normalize_billing_month(
        bill_details.get("Billing Month") or bill_details.get("Issue Date")
    ) or "2026-12"

    default_units = manager._parse_number(bill_details.get("Units Consumed"))
    default_amount = manager._parse_number(
        bill_details.get("Payable Within Due Date")
        or bill_details.get("Total Bill")
        or bill_details.get("Net Electricity Charges")
    )

    with st.form("sync_scanned_bill_form"):
        billing_month = st.text_input("Billing Month (YYYY-MM)", value=default_month)
        units = st.number_input(
            "Units Consumed",
            min_value=0.0,
            value=float(default_units) if default_units and default_units > 0 else 0.0,
            step=1.0
        )
        amount = st.number_input(
            "Bill Amount (PKR)",
            min_value=0.0,
            value=float(default_amount) if default_amount and default_amount >= 0 else 0.0,
            step=50.0
        )
        overwrite = st.checkbox("Update if this month already exists", value=True)
        save_btn = st.form_submit_button("Save Bill to All Modules")

        if save_btn:
            try:
                manager.add_bill(billing_month.strip(), units, amount, overwrite=overwrite)
                st.success(
                    f"Saved {billing_month.strip()} ({units:.2f} units, Rs. {amount:,.2f}). "
                    "Bill Management, Consumption Analysis, and Next Bill Prediction now use it."
                )
                st.rerun()
            except ValueError as err:
                st.error(str(err))
