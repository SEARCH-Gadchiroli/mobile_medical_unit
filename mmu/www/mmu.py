import frappe
from frappe import _
from frappe.utils import getdate, cint

no_cache = True


def format_date(date_val: str | None) -> str:
    if not date_val:
        return ""
    try:
        return getdate(date_val).strftime("%d-%m-%Y")
    except Exception:
        return str(date_val)


def get_context(context):
    # ── Auth ─────────────────────────────────────────────────────────────────
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/mmu"
        raise frappe.Redirect

    user_roles = frappe.get_roles(frappe.session.user)
    is_admin = "System Manager" in user_roles
    has_access = is_admin or any(
        r in user_roles for r in ["MMU Operator", "MMU Supervisor"]
    )
    if not has_access:
        frappe.throw(
            _("You do not have permission to view this page."),
            frappe.PermissionError,
        )

    # ── Filter params ─────────────────────────────────────────────────────────
    form_dict = frappe.form_dict
    search      = form_dict.get("search", "").strip()
    area        = form_dict.get("area", "").strip()
    village     = form_dict.get("village", "").strip()
    sex         = form_dict.get("sex", "").strip()
    start_date  = form_dict.get("start_date", "").strip()
    end_date    = form_dict.get("end_date", "").strip()

    # Pagination
    page = cint(form_dict.get("page", 1))
    if page < 1:
        page = 1
    page_size   = 25
    limit_start = (page - 1) * page_size

    # ── Build query ───────────────────────────────────────────────────────────
    conditions = []
    values: dict = {}

    if search:
        conditions.append(
            "(patient_name LIKE %(search)s OR patient_unique_id LIKE %(search)s OR name LIKE %(search)s)"
        )
        values["search"] = f"%{search}%"

    if area:
        conditions.append("area_name = %(area)s")
        values["area"] = area

    if village:
        conditions.append("village_name = %(village)s")
        values["village"] = village

    if sex:
        conditions.append("patient_sex = %(sex)s")
        values["sex"] = sex

    if start_date:
        conditions.append("date_of_visit >= %(start_date)s")
        values["start_date"] = start_date

    if end_date:
        conditions.append("date_of_visit <= %(end_date)s")
        values["end_date"] = end_date

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    total_records = frappe.db.sql(
        f"SELECT COUNT(*) FROM `tabMMU Patient Record` WHERE {where_clause}",
        values,
    )[0][0]
    total_pages = (total_records + page_size - 1) // page_size

    records = frappe.db.sql(
        f"""
        SELECT
            name, date_of_visit, patient_unique_id, patient_name,
            area_name, village_name, patient_sex, total_age,
            age_years, age_months, age_days,
            diagnosis_1, diagnosis_2, diagnosis_3, diagnosis_4, diagnosis_5, diagnosis_6,
            dental_diagnosis, dental_diagnosis_2,
            patient_referred, patient_referred_by_doctor, patient_newly_diag,
            followup_hypertension, followup_diabetes, followup_chronic_disease,
            creation
        FROM `tabMMU Patient Record`
        WHERE {where_clause}
        ORDER BY date_of_visit DESC, creation DESC
        LIMIT {limit_start}, {page_size}
        """,
        values,
        as_dict=True,
    )

    for rec in records:
        rec["formatted_date"] = format_date(rec.get("date_of_visit"))
        if rec.get("date_of_visit"):
            rec["date_of_visit"] = str(rec["date_of_visit"])
        if rec.get("creation"):
            rec["creation"] = str(rec["creation"])

        # Build a short diagnoses summary
        diags = [
            d for d in [
                rec.get("diagnosis_1"), rec.get("diagnosis_2"),
                rec.get("diagnosis_3"), rec.get("diagnosis_4"),
                rec.get("diagnosis_5"), rec.get("diagnosis_6"),
                rec.get("dental_diagnosis"), rec.get("dental_diagnosis_2"),
            ] if d and d != "Blank"
        ]
        rec["diagnoses_summary"] = ", ".join(diags[:3]) + (" …" if len(diags) > 3 else "")

    # ── Filter dropdown lists ─────────────────────────────────────────────────
    filter_areas = [
        r[0] for r in frappe.db.sql(
            "SELECT DISTINCT area_name FROM `tabMMU Patient Record` WHERE area_name IS NOT NULL AND area_name != '' ORDER BY area_name ASC"
        )
    ]
    filter_villages = [
        r[0] for r in frappe.db.sql(
            "SELECT DISTINCT village_name FROM `tabMMU Patient Record` WHERE village_name IS NOT NULL AND village_name != '' ORDER BY village_name ASC"
        )
    ]

    user_fullname = (
        frappe.db.get_value("User", frappe.session.user, "full_name")
        or frappe.session.user
    )

    context.update({
        "title": _("MMU Records — SEARCH Gadchiroli"),
        "user_fullname": user_fullname,
        "records": records,
        "total_records": total_records,
        "total_pages": total_pages,
        "current_page": page,
        "page_size": page_size,
        "filters": {
            "search": search,
            "area": area,
            "village": village,
            "sex": sex,
            "start_date": start_date,
            "end_date": end_date,
        },
        "filter_areas": filter_areas,
        "filter_villages": filter_villages,
    })
    return context
