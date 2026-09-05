frappe.pages['mmu_patient_record'].on_page_load = function(wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'MMU Patient Record',
        single_column: true
    });

    // Render the custom HTML template
    $(wrapper).find('.layout-main-section').empty().html(frappe.render_template('mmu_patient_record', {}));

    // Local state
    let activeRecordName = null;
    let masterData = null;   // loaded once on init

    // Set today's date as default
    const today = frappe.datetime.get_today();
    $('#date_of_visit').val(today);

    // ── Load master data then initialize the form ────────────────────────────
    frappe.call({
        method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.get_master_data',
        callback: function(r) {
            if (r.message) {
                masterData = r.message;
                populateAreaDropdown();
                initDiagnosisAutocompletes();
            }
        }
    });

    initPatientAutocomplete();

    // ── Area → Village cascading selects ────────────────────────────────────
    function populateAreaDropdown() {
        const $areaSelect = $('#area_name');
        $areaSelect.find('option:not(:first)').remove();
        (masterData.areas || []).forEach(function(a) {
            $areaSelect.append(`<option value="${a.name}" data-code="${a.code}">${a.name}</option>`);
        });
    }

    function populateVillageDropdown(areaCode) {
        const $vilSelect = $('#village_name');
        $vilSelect.find('option:not(:first)').remove();
        const villages = (masterData.villages || {})[String(areaCode)] || [];
        villages.forEach(function(v) {
            $vilSelect.append(`<option value="${v.name}" data-code="${v.code}">${v.name}</option>`);
        });
    }

    $(document).on('change', '#area_name', function() {
        const selected = $(this).find(':selected');
        const code = selected.data('code') || 0;
        const name = selected.val() || '';
        $('#area_code').val(code);
        // Reset village
        $('#village_name').val('');
        $('#village_code').val(0);
        if (code) {
            populateVillageDropdown(code);
        } else {
            $('#village_name').find('option:not(:first)').remove();
        }
    });

    function generateNextPatientId(force) {
        const villageCode = parseInt($('#village_code').val()) || 0;
        const villageName = $('#village_name').val() || '';
        if (!villageCode && !villageName) {
            if (force) frappe.msgprint(__('Please select a Village first.'));
            return;
        }

        const currentId = ($('#patient_unique_id').val() || '').trim();
        if (!force && currentId && !currentId.includes('/')) {
            return;
        }

        frappe.call({
            method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.get_next_patient_id',
            args: { village_code: villageCode, village_name: villageName },
            callback: function(r) {
                if (r.message && r.message.next_id) {
                    $('#patient_unique_id').val(r.message.next_id);
                }
            }
        });
    }

    $(document).on('change', '#village_name', function() {
        const selected = $(this).find(':selected');
        const code = selected.data('code') || 0;
        $('#village_code').val(code);

        if (!activeRecordName) {
            const currentId = ($('#patient_unique_id').val() || '').trim();
            if (!currentId || currentId.includes('/')) {
                generateNextPatientId(false);
            }
        }
    });

    $(document).on('click', '#btn-auto-patient-id', function() {
        generateNextPatientId(true);
    });

    // ── Patient Referred conditional show/hide ───────────────────────────────
    $(document).on('change', '#patient_referred', function() {
        const val = $(this).val();
        if (val && val !== 'No' && val !== 'Not Applicable' && val !== '') {
            $('#referred-where-row').show();
        } else {
            $('#referred-where-row').hide();
            $('#patient_referred_where').val('');
        }
    });

    // ── Age calculation ──────────────────────────────────────────────────────
    $(document).on('input change', '.age-num-input', function() {
        calculateTotalAge();
    });

    function calculateTotalAge() {
        const days   = parseInt($('#age_days').val()) || 0;
        const months = parseInt($('#age_months').val()) || 0;
        const years  = parseInt($('#age_years').val()) || 0;
        let total = years + (months / 12.0) + (days / 365.25);
        if (total < 0) total = 0;
        $('#total_age').val(total.toFixed(2));
    }

    // ── Patient ID Autocomplete ──────────────────────────────────────────────
    function initPatientAutocomplete() {
        const $input = $('#patient_unique_id');
        const $dropdown = $('#patient-autocomplete-results');

        bindLinkSearch($input, $dropdown, 'Patient', null, function(item) {
            $input.val(item.value);
            $input.attr('data-selected-id', item.value);
            fetchPatientDetails(item.value);
        });
    }

    function fetchPatientDetails(patient_id) {
        const date_of_visit = $('#date_of_visit').val() || today;
        frappe.call({
            method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.get_patient_details',
            args: { patient_id: patient_id, date_of_visit: date_of_visit },
            callback: function(r) {
                if (r.message && !r.message.error) {
                    const d = r.message;
                    $('#patient_name').val(d.patient_name || '');
                    $('#patient_sex').val(d.patient_sex || '');

                    // Try to match area by name from patient record
                    const areaName = d.area_name || '';
                    const $areaOpt = $('#area_name option').filter(function() {
                        return $(this).val() === areaName;
                    });
                    if ($areaOpt.length) {
                        $('#area_name').val(areaName).trigger('change');
                        // After change populates villages, try to set village
                        setTimeout(function() {
                            const vilName = d.village_name || '';
                            const $vilOpt = $('#village_name option').filter(function() {
                                return $(this).val() === vilName;
                            });
                            if ($vilOpt.length) {
                                $('#village_name').val(vilName).trigger('change');
                            }
                        }, 50);
                    } else {
                        // Fallback: just set text (no coded match)
                        $('#area_name').val('');
                        $('#area_code').val(0);
                    }

                    $('#age_days').val(d.age_days || 0);
                    $('#age_months').val(d.age_months || 0);
                    $('#age_years').val(d.age_years || 0);
                    $('#total_age').val((d.total_age || 0).toFixed(2));
                } else if (r.message && r.message.error) {
                    frappe.show_alert({ message: r.message.error, indicator: 'orange' });
                }
            }
        });
    }

    // Recalculate age when visit date changes
    $(document).on('change', '#date_of_visit', function() {
        const pid = $('#patient_unique_id').attr('data-selected-id');
        if (pid) fetchPatientDetails(pid);
    });

    // ── Diagnosis Autocomplete (filtered from DIAGNOSES list) ────────────────
    function initDiagnosisAutocompletes() {
        $('.diagnosis-input').each(function() {
            const $input = $(this);
            const $dropdown = $input.siblings('.autocomplete-dropdown');
            const codeField = $input.data('code-field');

            bindLocalSearch($input, $dropdown, masterData.diagnoses, function(item) {
                $input.val(item.name);
                if (codeField) {
                    $('#' + codeField).val(item.code);
                }
            });
        });
    }

    // ── Medicine Autocomplete (filtered from MEDICINES list) ─────────────────
    function initMedicineAutocompletes() {
        $('.medicine-search').each(function() {
            const $input = $(this);
            const $dropdown = $input.siblings('.autocomplete-dropdown');
            const $codeHidden = $input.closest('.medicine-row').find('.medicine-code');

            bindLocalSearch($input, $dropdown, masterData.medicines, function(item) {
                $input.val(item.name);
                $codeHidden.val(item.code);
                $input.closest('.medicine-row').find('.medicine-qty').focus().select();
            });
        });
    }

    // ── Local search autocomplete (against JS array, no API call) ────────────
    function bindLocalSearch($input, $dropdown, dataList, onSelect) {
        $input.on('focus input', function() {
            const query = $input.val().toLowerCase().trim();
            // Show first 15 results on empty focus, filter when typing
            const results = query
                ? dataList.filter(function(d) {
                    return d.name.toLowerCase().includes(query) ||
                           String(d.code).includes(query);
                  }).slice(0, 15)
                : dataList.slice(0, 15);

            $dropdown.empty();
            if (results.length > 0) {
                results.forEach(function(item) {
                    const $item = $(`<div class="autocomplete-item">${item.name}</div>`);
                    $item.on('mousedown', function(e) {
                        e.preventDefault();
                        onSelect(item);
                        $dropdown.addClass('hidden');
                    });
                    $dropdown.append($item);
                });
                $dropdown.removeClass('hidden');
            } else {
                $dropdown.addClass('hidden');
            }
        });

        $input.on('blur', function() {
            setTimeout(function() { $dropdown.addClass('hidden'); }, 200);
        });

        $(document).on('click', function(e) {
            if (!$input.is(e.target) && !$dropdown.is(e.target) && $dropdown.has(e.target).length === 0) {
                $dropdown.addClass('hidden');
            }
        });
    }

    // ── Frappe Link search (for Patient ID only) ─────────────────────────────
    function bindLinkSearch($input, $dropdown, doctype, filters, onSelect) {
        $input.on('focus input', function() {
            const query = $input.val();
            if (!query || query.length < 1) {
                $dropdown.addClass('hidden');
                return;
            }

            frappe.call({
                method: 'frappe.desk.search.search_link',
                args: {
                    txt: query,
                    doctype: doctype,
                    filters: filters ? JSON.stringify(filters) : undefined,
                    limit: 10
                },
                callback: function(r) {
                    $dropdown.empty();
                    if (r.message && r.message.length > 0) {
                        r.message.forEach(function(item) {
                            const $item = $(`<div class="autocomplete-item">${item.value}</div>`);
                            $item.on('click', function() {
                                onSelect(item);
                                $dropdown.addClass('hidden');
                            });
                            $dropdown.append($item);
                        });
                        $dropdown.removeClass('hidden');
                    } else {
                        $dropdown.addClass('hidden');
                    }
                }
            });
        });

        $(document).on('click', function(e) {
            if (!$input.is(e.target) && !$dropdown.is(e.target) && $dropdown.has(e.target).length === 0) {
                $dropdown.addClass('hidden');
            }
        });
    }

    // ── Save Record ──────────────────────────────────────────────────────────
    function saveRecord() {
        if (!$('#date_of_visit').val()) {
            frappe.msgprint(__('Please select Date of visit.'));
            return;
        }
        if (!$('#patient_unique_id').val()) {
            frappe.msgprint(__('Please select Patient Unique ID.'));
            return;
        }
        if (!$('#patient_name').val()) {
            frappe.msgprint(__('Please input Patient Name.'));
            return;
        }

        const medicines = [];
        $('.medicine-row').each(function() {
            const med_name = $(this).find('.medicine-search').val().trim();
            const med_code = parseInt($(this).find('.medicine-code').val()) || 0;
            const med_qty  = parseInt($(this).find('.medicine-qty').val()) || 0;
            if (med_name && med_name !== 'Blank') {
                medicines.push({ medicine: med_name, medicine_code: med_code, quantity: med_qty });
            }
        });

        const formData = {
            name: activeRecordName || null,
            date_of_visit: $('#date_of_visit').val(),
            patient_unique_id: $('#patient_unique_id').val(),
            patient_name: $('#patient_name').val(),
            area_name: $('#area_name').val(),
            area_code: parseInt($('#area_code').val()) || 0,
            village_name: $('#village_name').val(),
            village_code: parseInt($('#village_code').val()) || 0,
            age_days: parseInt($('#age_days').val()) || 0,
            age_months: parseInt($('#age_months').val()) || 0,
            age_years: parseInt($('#age_years').val()) || 0,
            total_age: parseFloat($('#total_age').val()) || 0.0,
            patient_sex: $('#patient_sex').val(),
            diagnosis_1: $('#diagnosis_1').val(),
            diag_code_1: parseInt($('#diag_code_1').val()) || 0,
            diagnosis_2: $('#diagnosis_2').val(),
            diag_code_2: parseInt($('#diag_code_2').val()) || 0,
            diagnosis_3: $('#diagnosis_3').val(),
            diag_code_3: parseInt($('#diag_code_3').val()) || 0,
            diagnosis_4: $('#diagnosis_4').val(),
            diag_code_4: parseInt($('#diag_code_4').val()) || 0,
            diagnosis_5: $('#diagnosis_5').val(),
            diag_code_5: parseInt($('#diag_code_5').val()) || 0,
            diagnosis_6: $('#diagnosis_6').val(),
            diag_code_6: parseInt($('#diag_code_6').val()) || 0,
            dental_diagnosis: $('#dental_diagnosis').val(),
            diag_code_dental_1: parseInt($('#diag_code_dental_1').val()) || 0,
            dental_diagnosis_2: $('#dental_diagnosis_2').val(),
            diag_code_dental_2: parseInt($('#diag_code_dental_2').val()) || 0,
            patient_referred: $('#patient_referred').val(),
            patient_referred_where: $('#patient_referred_where').val(),
            patient_referred_by_doctor: $('#patient_referred_by_doctor').val(),
            patient_newly_diag: $('#patient_newly_diag').val(),
            followup_hypertension: $('#followup_hypertension').val(),
            followup_diabetes: $('#followup_diabetes').val(),
            followup_chronic_disease: $('#followup_chronic_disease').val(),
            census_match: $('#census_match').val() || null,
            matched_member_name: $('#matched_member_name').val() || null,
            matched_member_age: parseInt($('#matched_member_age').val()) || 0,
            match_confidence: parseFloat($('#match_confidence').val()) || 0.0,
            match_status: $('#match_status').val() || 'Unmatched',
            medicines: medicines,
        };

        frappe.call({
            method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.save_patient_record',
            args: { data: JSON.stringify(formData) },
            freeze: true,
            freeze_message: __('Saving patient record...'),
            callback: function(r) {
                if (r.message && !r.message.error) {
                    frappe.show_alert({ message: __('Patient record saved successfully'), indicator: 'green' });
                    enterModifyMode(r.message.name);
                    updateCensusDisplay(r.message);
                } else if (r.message && r.message.error) {
                    frappe.msgprint(r.message.error);
                }
            }
        });
    }

    // ── Census Display & Management ──────────────────────────────────────────
    function updateCensusDisplay(data) {
        data = data || {};
        const status = data.match_status || 'Unmatched';
        const household = data.census_match || '';
        const name = data.matched_member_name || '';
        const age = data.matched_member_age || 0;
        const confidence = data.match_confidence || 0;

        $('#census_match').val(household);
        $('#matched_member_name').val(name);
        $('#matched_member_age').val(age);
        $('#match_confidence').val(confidence);
        $('#match_status').val(status);

        $('#census-matched-household').text(household || '—');
        $('#census-matched-name').text(name || '—');
        $('#census-matched-age').text(age ? age : '—');
        $('#census-matched-confidence').text(confidence ? (confidence + '%') : '—');

        const $badge = $('#census-match-status-badge');
        $badge.removeClass('badge-unmatched badge-auto-matched badge-multiple-matches badge-manually-verified');

        if (status === 'Auto-Matched') {
            $badge.addClass('badge-auto-matched').text('Auto-Matched (' + confidence + '%)');
            $('#btn-clear-census').removeClass('hidden');
        } else if (status === 'Manually Verified') {
            $badge.addClass('badge-manually-verified').text('Verified: ' + (household || 'Match'));
            $('#btn-clear-census').removeClass('hidden');
        } else if (status === 'Multiple Matches') {
            $badge.addClass('badge-multiple-matches').text('Multiple Matches');
            $('#btn-clear-census').addClass('hidden');
        } else {
            $badge.addClass('badge-unmatched').text('Unmatched');
            $('#btn-clear-census').addClass('hidden');
        }
    }

    // ── Reset Form ───────────────────────────────────────────────────────────
    function resetForm() {
        $('#patient-record-form')[0].reset();
        $('#patient_unique_id').removeAttr('data-selected-id');

        // Reset medicine rows
        $('.medicine-search').val('');
        $('.medicine-code').val('0');
        $('.medicine-qty').val('0');

        // Reset hidden code fields
        $('#area_code, #village_code, #diag_code_1, #diag_code_2, #diag_code_3, #diag_code_4, #diag_code_5, #diag_code_6').val('0');

        // Reset village dropdown
        $('#village_name').find('option:not(:first)').remove();

        // Reset followup selects to NO
        $('.followup-select').val('NO');

        // Hide referred-where
        $('#referred-where-row').hide();
        $('#patient_referred_where').val('');

        // Reset defaults
        $('#date_of_visit').val(today);
        $('#total_age').val('0.00');

        updateCensusDisplay({ match_status: 'Unmatched' });

        exitModifyMode();
    }

    // ── Modify Modal ─────────────────────────────────────────────────────────
    function openModifyModal() {
        $('#mmu-search-modal').removeClass('hidden');
        $('#mmu-record-search-input').val('').focus();
        searchRecords('');
    }

    function closeModifyModal() {
        $('#mmu-search-modal').addClass('hidden');
    }

    function searchRecords(query) {
        const $resultsList = $('#mmu-search-results-list');
        $resultsList.empty();

        if (!query) {
            $resultsList.append(`<p class="text-muted text-center py-3">Type to search records...</p>`);
            return;
        }

        frappe.call({
            method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.search_patient_records',
            args: { query: query },
            callback: function(r) {
                if (r.message && r.message.length > 0) {
                    r.message.forEach(function(record) {
                        const formattedDate = frappe.datetime.str_to_user(record.date_of_visit);
                        const $item = $(`
                            <div class="mmu-search-result-item" data-id="${record.name}">
                                <div class="result-main">
                                    <span class="result-title">${record.patient_name} (${record.patient_unique_id})</span>
                                    <span class="result-sub">${record.name} · ${record.area_name || ''} → ${record.village_name || ''}</span>
                                </div>
                                <span class="result-date">${formattedDate}</span>
                            </div>
                        `);
                        $item.on('click', function() {
                            loadRecord(record.name);
                            closeModifyModal();
                        });
                        $resultsList.append($item);
                    });
                } else {
                    $resultsList.append(`<p class="text-muted text-center py-3">No matching records found.</p>`);
                }
            }
        });
    }

    // ── Load Record into Form ────────────────────────────────────────────────
    function loadRecord(record_name) {
        frappe.call({
            method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.get_record_details',
            args: { record_name: record_name },
            freeze: true,
            freeze_message: __('Loading patient record...'),
            callback: function(r) {
                if (r.message && !r.message.error) {
                    const d = r.message;
                    enterModifyMode(d.name);

                    $('#date_of_visit').val(d.date_of_visit);
                    $('#patient_unique_id').val(d.patient_unique_id).attr('data-selected-id', d.patient_unique_id);
                    $('#patient_name').val(d.patient_name);

                    // Set area
                    const areaCode = d.area_code || 0;
                    const areaName = d.area_name || '';
                    $('#area_name').val(areaName);
                    $('#area_code').val(areaCode);
                    if (areaCode) {
                        populateVillageDropdown(areaCode);
                        setTimeout(function() {
                            $('#village_name').val(d.village_name || '');
                            $('#village_code').val(d.village_code || 0);
                        }, 50);
                    }

                    $('#age_days').val(d.age_days || 0);
                    $('#age_months').val(d.age_months || 0);
                    $('#age_years').val(d.age_years || 0);
                    $('#total_age').val((d.total_age || 0.0).toFixed(2));
                    $('#patient_sex').val(d.patient_sex || '');

                    // Diagnoses
                    const diagFields = [
                        ['diagnosis_1','diag_code_1'],
                        ['diagnosis_2','diag_code_2'],
                        ['diagnosis_3','diag_code_3'],
                        ['diagnosis_4','diag_code_4'],
                        ['diagnosis_5','diag_code_5'],
                        ['diagnosis_6','diag_code_6'],
                        ['dental_diagnosis','diag_code_dental_1'],
                        ['dental_diagnosis_2','diag_code_dental_2'],
                    ];
                    diagFields.forEach(function(pair) {
                        $('#' + pair[0]).val(d[pair[0]] || '');
                        $('#' + pair[1]).val(d[pair[1]] || 0);
                    });

                    // Referred
                    $('#patient_referred').val(d.patient_referred || '').trigger('change');
                    $('#patient_referred_where').val(d.patient_referred_where || '');
                    $('#patient_referred_by_doctor').val(d.patient_referred_by_doctor || '');
                    $('#patient_newly_diag').val(d.patient_newly_diag || '');

                    // Followup
                    $('#followup_hypertension').val(d.followup_hypertension || 'NO');
                    $('#followup_diabetes').val(d.followup_diabetes || 'NO');
                    $('#followup_chronic_disease').val(d.followup_chronic_disease || 'NO');

                    // Medicines — reset then fill
                    $('.medicine-search').val('');
                    $('.medicine-code').val('0');
                    $('.medicine-qty').val('0');

                    if (d.medicines && d.medicines.length > 0) {
                        d.medicines.forEach(function(med, idx) {
                            if (idx < 10) {
                                const $row = $(`.medicine-row[data-row-index="${idx + 1}"]`);
                                $row.find('.medicine-search').val(med.medicine || '');
                                $row.find('.medicine-code').val(med.medicine_code || 0);
                                $row.find('.medicine-qty').val(med.quantity || 0);
                            }
                        });
                    }

                    // Update census display
                    updateCensusDisplay(d);
                } else if (r.message && r.message.error) {
                    frappe.msgprint(r.message.error);
                }
            }
        });
    }

    // ── Delete Record ────────────────────────────────────────────────────────
    function deleteRecord() {
        if (!activeRecordName) {
            frappe.msgprint(__('Please load an existing record using "Modify" before trying to delete.'));
            return;
        }

        frappe.confirm(
            __('Are you sure you want to delete this MMU Patient Record? This action cannot be undone.'),
            function() {
                frappe.call({
                    method: 'mmu.mmu.page.mmu_patient_record.mmu_patient_record.delete_patient_record',
                    args: { record_name: activeRecordName },
                    freeze: true,
                    freeze_message: __('Deleting patient record...'),
                    callback: function(r) {
                        if (r.message && !r.message.error) {
                            frappe.show_alert({ message: __('Patient record deleted successfully'), indicator: 'red' });
                            resetForm();
                        } else if (r.message && r.message.error) {
                            frappe.msgprint(r.message.error);
                        }
                    }
                });
            }
        );
    }

    // ── Census Modal & Match Handlers ────────────────────────────────────────
    let currentCensusMatches = [];

    function openCensusModal() {
        const patientName = $('#patient_name').val().trim();
        const villageCode = parseInt($('#village_code').val()) || 0;
        const villageName = $('#village_name').val() || '';
        const patientSex = $('#patient_sex').val() || '';
        const patientAge = parseInt($('#age_years').val()) || parseInt($('#total_age').val()) || 0;

        if (!patientName) {
            frappe.msgprint(__('Please enter Patient Name first.'));
            return;
        }
        if (!villageCode && !villageName) {
            frappe.msgprint(__('Please select Village first.'));
            return;
        }

        $('#mmu-census-modal').removeClass('hidden');
        $('#mmu-census-patient-summary').html(`
            <strong>Patient:</strong> ${patientName}
            | <strong>Village:</strong> ${villageName || ('Code ' + villageCode)}
            | <strong>Age:</strong> ${patientAge}
            | <strong>Gender:</strong> ${patientSex || '—'}
        `);
        $('#mmu-census-results-table-container').html(`
            <p class="text-muted text-center py-3">Searching census records...</p>
        `);

        currentCensusMatches = [];

        const method = activeRecordName
            ? 'mmu.mmu.doctype.mmu_patient_record.mmu_patient_record.search_census_matches'
            : 'mmu.mmu.doctype.mmu_patient_record.mmu_patient_record.check_live_census_matches';

        const args = activeRecordName
            ? { record_name: activeRecordName }
            : {
                patient_name: patientName,
                village_code: villageCode,
                village_name: villageName,
                patient_sex: patientSex,
                patient_age: patientAge,
            };

        frappe.call({
            method: method,
            args: args,
            callback: function(r) {
                if (r.message && r.message.success) {
                    currentCensusMatches = r.message.matches || [];
                    renderCensusMatchesTable(currentCensusMatches);
                } else {
                    $('#mmu-census-results-table-container').html(`
                        <p class="text-danger text-center py-3">${r.message ? r.message.error : 'Error searching census records.'}</p>
                    `);
                }
            }
        });
    }

    function renderCensusMatchesTable(matches) {
        if (!matches || matches.length === 0) {
            $('#mmu-census-modal-title').text(__('Census Matches (0 found)'));
            $('#mmu-census-results-table-container').html(`
                <p class="text-muted text-center py-3">${__('No matching census records found for this patient.')}</p>
            `);
            return;
        }

        $('#mmu-census-modal-title').text(__('Census Matches ({0} found)', [matches.length]));

        let html = `
            <table class="table table-bordered table-hover" style="font-size: 13px; margin-bottom: 0;">
                <thead>
                    <tr style="background: #f8fafc;">
                        <th style="width: 40px;"></th>
                        <th>${__('Name')}</th>
                        <th>${__('Father Name')}</th>
                        <th>${__('Age')}</th>
                        <th>${__('Gender')}</th>
                        <th>${__('Household')}</th>
                        <th>${__('Confidence')}</th>
                    </tr>
                </thead>
                <tbody>
        `;

        matches.forEach(function(m, idx) {
            let confColor = m.confidence >= 100 ? '#059669' : m.confidence >= 90 ? '#2563eb' : m.confidence >= 70 ? '#d97706' : '#dc2626';
            html += `
                <tr>
                    <td style="text-align: center;"><input type="radio" name="page_census_match" value="${idx}" ${idx === 0 ? 'checked' : ''}></td>
                    <td><strong>${m.member_first_name || ''}</strong></td>
                    <td>${m.member_father_name || ''}</td>
                    <td>${m.age || 0}</td>
                    <td>${m.gender || ''}</td>
                    <td><small>${m.household || ''}</small></td>
                    <td><span style="color: ${confColor}; font-weight: 700;">${m.confidence}%</span></td>
                </tr>
            `;
        });

        html += `</tbody></table>`;
        $('#mmu-census-results-table-container').html(html);
    }

    function confirmPageCensus() {
        const selectedIdx = $('input[name="page_census_match"]:checked').val();
        if (selectedIdx === undefined || !currentCensusMatches[parseInt(selectedIdx)]) {
            frappe.msgprint(__('Please select a census match.'));
            return;
        }

        const selected = currentCensusMatches[parseInt(selectedIdx)];

        updateCensusDisplay({
            match_status: 'Manually Verified',
            census_match: selected.household,
            matched_member_name: selected.member_name,
            matched_member_age: selected.age,
            match_confidence: selected.confidence,
        });

        if (activeRecordName) {
            frappe.call({
                method: 'mmu.mmu.doctype.mmu_patient_record.mmu_patient_record.confirm_census_match',
                args: {
                    record_name: activeRecordName,
                    household: selected.household,
                    member_name: selected.member_name,
                    member_age: selected.age,
                    confidence: selected.confidence,
                },
                callback: function(cr) {
                    if (cr.message && cr.message.success) {
                        frappe.show_alert({ message: __('Census match confirmed!'), indicator: 'green' });
                    }
                }
            });
        } else {
            frappe.show_alert({ message: __('Census match selected! It will be saved with the record.'), indicator: 'green' });
        }

        closeCensusModal();
    }

    function clearCensusMatch() {
        updateCensusDisplay({
            match_status: 'Unmatched',
            census_match: '',
            matched_member_name: '',
            matched_member_age: 0,
            match_confidence: 0,
        });
        frappe.show_alert({ message: __('Census match cleared'), indicator: 'blue' });
    }

    function closeCensusModal() {
        $('#mmu-census-modal').addClass('hidden');
    }

    // ── Modify Mode helpers ──────────────────────────────────────────────────
    function enterModifyMode(record_name) {
        activeRecordName = record_name;
        $('#active-record-id').text(record_name);
        $('#active-record-badge').removeClass('hidden');
    }

    function exitModifyMode() {
        activeRecordName = null;
        $('#active-record-id').text('');
        $('#active-record-badge').addClass('hidden');
    }

    // ── Button and modal event bindings ──────────────────────────────────────
    $(document).on('click', '#btn-save',   saveRecord);
    $(document).on('click', '#btn-reset',  resetForm);
    $(document).on('click', '#btn-modify', openModifyModal);
    $(document).on('click', '#btn-delete', deleteRecord);
    $(document).on('click', '.mmu-modal-close:not(.mmu-census-modal-close)', closeModifyModal);
    $(document).on('click', '#clear-modify-mode', exitModifyMode);
    $(document).on('input', '#mmu-record-search-input', function() {
        searchRecords($(this).val());
    });

    // Census event bindings
    $(document).on('click', '#btn-find-census', openCensusModal);
    $(document).on('click', '#btn-clear-census', clearCensusMatch);
    $(document).on('click', '#btn-confirm-page-census', confirmPageCensus);
    $(document).on('click', '.mmu-census-modal-close', closeCensusModal);
};