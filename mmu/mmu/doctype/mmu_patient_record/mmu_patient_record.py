# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MMUPatientRecord(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF
		from mmu.mmu.doctype.mmu_patient_record_medicine.mmu_patient_record_medicine import MMUPatientRecordMedicine

		age_days: DF.Int
		age_months: DF.Int
		age_years: DF.Int
		area_code: DF.Int
		area_name: DF.Data | None
		census_match: DF.Link | None
		census_member_id: DF.Data | None
		date_of_visit: DF.Date
		dental_diagnosis: DF.Data | None
		dental_diagnosis_2: DF.Data | None
		diag_code_1: DF.Int
		diag_code_2: DF.Int
		diag_code_3: DF.Int
		diag_code_4: DF.Int
		diag_code_5: DF.Int
		diag_code_6: DF.Int
		diag_code_dental_1: DF.Int
		diag_code_dental_2: DF.Int
		diagnosis_1: DF.Data | None
		diagnosis_2: DF.Data | None
		diagnosis_3: DF.Data | None
		diagnosis_4: DF.Data | None
		diagnosis_5: DF.Data | None
		diagnosis_6: DF.Data | None
		followup_chronic_disease: DF.Literal["", "Yes", "NO"]
		followup_diabetes: DF.Literal["", "Yes", "NO"]
		followup_hypertension: DF.Literal["", "Yes", "NO"]
		match_confidence: DF.Float
		match_status: DF.Literal["Unmatched", "Auto-Matched", "Multiple Matches", "Manually Verified"]
		matched_member_age: DF.Int
		matched_member_name: DF.Data | None
		medicines: DF.Table[MMUPatientRecordMedicine]
		naming_series: DF.Literal["MMU-REC-.YYYY.-.#####"]
		patient_name: DF.Data | None
		patient_newly_diag: DF.Literal["", "Yes", "No"]
		patient_referral: DF.Link | None
		patient_referred: DF.Data | None
		patient_referred_by_doctor: DF.Data | None
		patient_referred_where: DF.Data | None
		patient_sex: DF.Literal["", "Male", "Female", "Other"]
		patient_unique_id: DF.Data
		total_age: DF.Float
		village_code: DF.Int
		village_name: DF.Link | None
	# end: auto-generated types

	def before_validate(self):
		self.flags.ignore_links = True

	def before_insert(self):
		if not self.patient_unique_id and (self.village_code or self.village_name):
			from mmu.mmu.page.mmu_patient_record.mmu_patient_record import get_next_patient_id
			next_data = get_next_patient_id(self.village_code, self.village_name)
			if next_data.get("next_id"):
				self.patient_unique_id = next_data.get("next_id")

	def after_insert(self):
		"""Preliminary auto-match on creation — exact matches get auto-saved,
		multiple matches are flagged for admin review."""
		self.match_with_census()

	def _get_census_matches(self):
		"""
		Core matching logic: find Census Family Member records matching patient.
		Returns a list of match dicts with confidence scores.
		Does NOT save anything — caller decides what to do with results.
		"""
		return get_census_matches_helper(
			patient_name=self.patient_name,
			village_code=self.village_code,
			village_name=self.village_name,
			patient_sex=self.patient_sex,
			patient_age=int(self.age_years or self.total_age or 0)
		)

	def match_with_census(self):
		"""
		Preliminary auto-match on insert.
		- Exact match (100% confidence) → auto-save as Auto-Matched
		- Multiple matches → flag as Multiple Matches for admin review
		- No matches → Unmatched
		"""
		if self.match_status == "Manually Verified":
			return

		matches = self._get_census_matches()

		if not matches:
			self._set_unmatched()
			return

		# Check for exact match (100% confidence)
		exact_matches = [m for m in matches if m["confidence"] == 100.0]

		if len(exact_matches) == 1:
			match = exact_matches[0]
			self.census_match = match["household"]
			self.census_member_id = match.get("member_id") or f"{match['household']}-{match.get('identification_number', 1)}"
			self.matched_member_name = match["member_name"]
			self.matched_member_age = match["age"]
			self.match_confidence = match["confidence"]
			self.match_status = "Auto-Matched"
			try:
				self.db_set({
					"census_match": self.census_match,
					"census_member_id": self.census_member_id,
					"matched_member_name": self.matched_member_name,
					"matched_member_age": self.matched_member_age,
					"match_confidence": self.match_confidence,
					"match_status": self.match_status,
				})
			except Exception:
				pass
			frappe.msgprint("Patient is a citizen already (Exact Census match found).", alert=True)

		elif len(matches) == 1:
			# Single non-exact match — auto-save but with lower confidence
			match = matches[0]
			self.census_match = match["household"]
			self.census_member_id = match.get("member_id") or f"{match['household']}-{match.get('identification_number', 1)}"
			self.matched_member_name = match["member_name"]
			self.matched_member_age = match["age"]
			self.match_confidence = match["confidence"]
			self.match_status = "Auto-Matched"
			try:
				self.db_set({
					"census_match": self.census_match,
					"census_member_id": self.census_member_id,
					"matched_member_name": self.matched_member_name,
					"matched_member_age": self.matched_member_age,
					"match_confidence": self.match_confidence,
					"match_status": self.match_status,
				})
			except Exception:
				pass

		else:
			# Multiple matches — flag for admin review
			self.match_status = "Multiple Matches"
			try:
				self.db_set({
					"match_status": self.match_status,
				})
			except Exception:
				pass

	def _set_unmatched(self):
		self.match_status = "Unmatched"
		self.census_match = None
		self.census_member_id = None
		self.matched_member_name = None
		self.matched_member_age = 0
		self.match_confidence = 0.0
		try:
			self.db_set({
				"census_match": None,
				"census_member_id": None,
				"matched_member_name": None,
				"matched_member_age": 0,
				"match_confidence": 0.0,
				"match_status": "Unmatched",
			})
		except Exception:
			pass


MARATHI_TO_CENSUS_VILLAGE = {
	"राजोली": "Rajoli",
	"कन्‍हाळटोला सालेभट्टी": "Kanhalatola (Salebhatti)",
	"तोडे": "Tode",
	"गातापेडी": "Gatapedi",
	"पांढरसडा": "Pandharsada",
	"फाशीटोला": "Fashitola",
	"कन्‍हाळगांव": "Kanhalgaon",
	"दुसानटोला": "Dusantola",
	"मोहली टोला": "Mohli Tola",
	"भुरानटोला": "Bhurantola",
	"मिचगांव बु": "Michgaon Bu",
	"गुजनवाडी": "Gujanwadi",
	"मासरगाटा": "Masargata",
	"बोरी": "Bori",
	"निमनवाडा": "Nimnawada",
	"मिचटोला": "Michtola",
	"सालईटोला": "Salaaitola",
	"सिंगापूर": "Singapur",
	"काकडयेली": "Kakadyeli",
	"लेखा": "Lekha",
	"दुधमाळा": "Dudhamala",
	"मोहली": "Mohli Tola",
	"मेंढाटोला": "Mendha",
	"गट्टेपायली": "Gattepayli",
	"होरेकसा": "Horeksa",
	"महावाडा गिरोला": "Mahawada",
	"गिरोला": "Girola",
	"उदेगांव": "Udegaon",
	"परसवाडी": "Parsawadi",
	"मेंढा": "Mendha",
	"येरंडी": "Yerandi",
	"कुसुमटोला": "Kusumtola",
	"रेंगाटोला": "Rengatola",
	"टविटोला": "Tavitola",
	"गट्टानेली": "Gattanelli",
	"मुंजालगोंदी": "Munjalgondi",
	"माळंदा": "Malanda",
	"पवनी": "Pavni",
	"कोवानटोला": "Kowantola",
	"दराची - चव्‍हेला": "Darachi (Chavhela)",
	"वडगाव चिचोली": "Vadgaon (Chicholi)",
	"वाघभुमी": "Waghbhumi",
	"खरकाडी": "Kharkadi",
	"मरकेगांव तुकुम": "Markegaon (Tukum)",
}

CENSUS_VILLAGE_LIST = [
	'Bhurantola', 'Bori', 'Darachi (Chavhela)', 'Dudhamala', 'Dusantola', 'Fashitola', 'Gatapedi',
	'Gattanelli', 'Gattepayli', 'Girola', 'Gujanwadi', 'Horeksa', 'Kakadyeli', 'Kanhalatola (Salebhatti)',
	'Kanhalgaon', 'Kharkadi', 'Kowantola', 'Kusumtola', 'Lekha', 'Mahawada', 'Malanda', 'Markegaon (Tukum)',
	'Masargata', 'Mendha', 'Michgaon Bu', 'Michtola', 'Mohli Tola', 'Munjalgondi', 'Nimnawada',
	'Pandharsada', 'Parsawadi', 'Pavni', 'Rajoli', 'Rengatola', 'Salaaitola', 'Singapur', 'Tavitola',
	'Tode', 'Udegaon', 'Vadgaon (Chicholi)', 'Waghbhumi', 'Yerandi'
]


def get_census_matches_helper(
	patient_name: str | None,
	village_code: int = 0,
	village_name: str | None = None,
	patient_sex: str | None = None,
	patient_age: int | float = 0
) -> list:
	"""
	Helper function to find Census Family Member records matching given criteria.
	Cross-references MMU patient details with Census Household database.
	"""
	if not patient_name:
		return []

	name_parts = patient_name.strip().split()
	if not name_parts:
		return []

	patient_first = name_parts[0].lower()
	patient_father = name_parts[1].lower() if len(name_parts) > 1 else ""
	patient_last = name_parts[-1].lower() if len(name_parts) > 2 else ""

	# Determine target census village name
	census_vname = MARATHI_TO_CENSUS_VILLAGE.get(village_name, "")
	if not census_vname and village_name:
		for cv in CENSUS_VILLAGE_LIST:
			if cv.lower() in village_name.lower() or village_name.lower() in cv.lower():
				census_vname = cv
				break

	# Fetch candidate members matching first name
	query = """
		SELECT
			cfm.name,
			cfm.identification_number,
			cfm.member_name,
			cfm.age,
			cfm.gender,
			cfm.parent as household,
			ch.village,
			ch.village_number,
			ch.caste_of_head
		FROM `tabCensus Family Member` cfm
		JOIN `tabCensus Household` ch ON cfm.parent = ch.name
		WHERE cfm.member_name LIKE %(name_query)s
	"""
	candidates = frappe.db.sql(query, {"name_query": f"%{patient_first}%"}, as_dict=True)

	p_age = int(patient_age or 0)
	results = []

	for c in candidates:
		m_name = (c.member_name or "").lower()
		m_parts = m_name.split()
		m_first = m_parts[0] if m_parts else ""
		m_father = m_parts[1] if len(m_parts) > 1 else ""
		m_last = m_parts[-1] if len(m_parts) > 2 else ""

		# First name must match
		if not (m_first == patient_first or m_first.startswith(patient_first) or patient_first.startswith(m_first)):
			continue

		score = 0.0

		# Village matching (40 pts)
		same_village = False
		if census_vname and c.village and (census_vname.lower() == c.village.lower() or census_vname.lower() in c.village.lower() or c.village.lower() in census_vname.lower()):
			same_village = True
			score += 40.0
		elif not census_vname and village_name and c.village and village_name.lower() in c.village.lower():
			same_village = True
			score += 40.0

		# First name match (20 pts)
		if m_first == patient_first:
			score += 20.0
		else:
			score += 10.0

		# Father/Middle name match (20 pts)
		if patient_father:
			if m_father == patient_father:
				score += 20.0
			elif m_father and (m_father.startswith(patient_father) or patient_father.startswith(m_father)):
				score += 15.0
			elif patient_father in m_name:
				score += 10.0

		# Last name match (10 pts)
		if patient_last:
			if m_last == patient_last:
				score += 10.0
			elif patient_last in m_name:
				score += 5.0
		elif not patient_last and patient_father:
			if patient_father in m_parts:
				score += 10.0

		# Age match (10 pts)
		c_age = int(c.age or 0)
		if p_age > 0 and c_age > 0:
			age_diff = abs(p_age - c_age)
			if age_diff == 0:
				score += 10.0
			elif age_diff <= 2:
				score += 8.0
			elif age_diff <= 5:
				score += 5.0

		# Exact match bonus: same village + exact full name
		if same_village and m_name == patient_name.strip().lower():
			score = 100.0

		score = min(100.0, score)

		# Gender display
		gender_display = "Male" if str(c.gender) == "1" else ("Female" if str(c.gender) == "2" else (c.gender or ""))

		id_num = c.identification_number or 1
		member_id = f"{c.household}-{id_num}"

		if score >= 40.0 or same_village:
			results.append({
				"household": c.household,
				"member_id": member_id,
				"identification_number": id_num,
				"member_name": c.member_name,
				"member_first_name": m_first.title(),
				"member_father_name": m_father.title(),
				"age": c.age or 0,
				"gender": gender_display,
				"village": c.village or "",
				"confidence": round(score, 1),
				"caste": c.caste_of_head or "",
			})

	results.sort(key=lambda x: x["confidence"], reverse=True)
	return results


@frappe.whitelist()
def search_census_matches(
	record_name: str | None = None,
	patient_name: str | None = None,
	village_code: int = 0,
	village_name: str | None = None,
	patient_sex: str | None = None,
	age_years: int | float = 0,
	total_age: int | float = 0
) -> list:
	"""
	Whitelisted API to search census matches for an MMU Patient Record.
	Can be called with record_name OR with individual fields from new/edit form.
	"""
	try:
		if record_name and frappe.db.exists("MMU Patient Record", record_name):
			doc = frappe.get_doc("MMU Patient Record", record_name)
			return doc._get_census_matches()

		age = int(age_years or total_age or 0)
		return get_census_matches_helper(
			patient_name=patient_name,
			village_code=village_code,
			village_name=village_name,
			patient_sex=patient_sex,
			patient_age=age
		)
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "MMU search_census_matches Error")
		return []


@frappe.whitelist()
def check_live_census_matches(
	patient_name: str | None = None,
	village_code: int = 0,
	village_name: str | None = None,
	patient_sex: str | None = None,
	patient_age: int = 0
) -> dict:
	"""
	Whitelisted API to check census matches on the fly (before save).
	"""
	try:
		matches = get_census_matches_helper(
			patient_name=patient_name,
			village_code=int(village_code or 0),
			village_name=village_name,
			patient_sex=patient_sex,
			patient_age=int(patient_age or 0)
		)
		return {
			"success": True,
			"matches": matches,
			"patient_info": {
				"name": patient_name,
				"age": int(patient_age or 0),
				"gender": patient_sex,
				"village_name": village_name,
				"village_code": village_code,
			}
		}
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "MMU check_live_census_matches Error")
		return {"success": False, "error": str(e)}


@frappe.whitelist()
def confirm_census_match(
	record_name: str,
	household: str,
	member_name: str,
	member_age: int | float = 0,
	confidence: float = 100.0,
	member_id: str | None = None
) -> dict:
	"""
	Whitelisted API to confirm a selected census match for an MMU Patient Record.
	Sets match_status to 'Manually Verified' and saves census_member_id.
	"""
	try:
		doc = frappe.get_doc("MMU Patient Record", record_name)
		if not member_id and household and member_name:
			member = frappe.db.get_value(
				"Census Family Member",
				{"parent": household, "member_name": member_name},
				["identification_number"],
				as_dict=True
			)
			id_num = member.identification_number if member and member.identification_number else 1
			member_id = f"{household}-{id_num}"

		doc.db_set({
			"census_match": household,
			"census_member_id": member_id,
			"matched_member_name": member_name,
			"matched_member_age": int(member_age),
			"match_confidence": float(confidence),
			"match_status": "Manually Verified",
		})
		frappe.db.commit()

		return {
			"success": True,
			"message": f"Census match confirmed for {record_name}",
			"census_member_id": member_id
		}
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "MMU confirm_census_match Error")
		return {"success": False, "error": str(e)}

