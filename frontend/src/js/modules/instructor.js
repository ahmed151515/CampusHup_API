document.addEventListener('DOMContentLoaded', async () => {
    const instructorForm = document.getElementById('instructorForm');
    const btnSave = document.getElementById('btnSave');
    const btnCancel = document.getElementById('btnCancel');
    const btnReset = document.getElementById('btnReset');
    
    const urlParams = new URLSearchParams(window.location.search);
    const collegeId = urlParams.get('id');
    const isEditMode = !!collegeId;
    const session = JSON.parse(sessionStorage.getItem('campusHubSession') || localStorage.getItem('campusHubSession'));

    if (isEditMode) {
        try {
            const response = await fetch(`https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/accounts/faculty/${collegeId}/`, {
                headers: { 'Authorization': `Bearer ${session.accessToken}` }
            });
            if (!response.ok) throw new Error('Failed to fetch');
            const data = await response.json();
            
            instructorForm.querySelector('[name="first_name"]').value = data.first_name || '';
            instructorForm.querySelector('[name="last_name"]').value = data.last_name || '';
            instructorForm.querySelector('[name="email"]').value = data.email || '';
            instructorForm.querySelector('[name="college_id"]').value = data.college_id || '';
            instructorForm.querySelector('[name="department"]').value = data.department || '';
            instructorForm.querySelector('[name="college_id"]').readOnly = true;
        } catch (err) {
            showToast('Failed to load data', 'error');
        }
    }

    btnSave?.addEventListener('click', async (e) => {
        e.preventDefault();
        
        const payload = {
            first_name: instructorForm.querySelector('[name="first_name"]').value.trim(),
            last_name: instructorForm.querySelector('[name="last_name"]').value.trim(),
            email: instructorForm.querySelector('[name="email"]').value.trim(),
            college_id: instructorForm.querySelector('[name="college_id"]').value.trim(),
            department: instructorForm.querySelector('[name="department"]').value.trim()
        };

        const url = isEditMode 
            ? `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/accounts/faculty/${collegeId}/` 
            : 'https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/accounts/faculty/';

        try {
            const response = await fetch(url, {
                method: isEditMode ? 'PUT' : 'POST',
                headers: { 
                    'Authorization': `Bearer ${session.accessToken}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                showToast(isEditMode ? 'Updated successfully' : 'Added successfully');
                setTimeout(() => window.location.href = 'instructors-list.html', 1000);
            } else {
                const errorData = await response.json();
                console.error("Server Error:", errorData);
                showToast('Error: Check your inputs', 'error');
            }
        } catch (err) {
            showToast('Server connection error', 'error');
        }
    });

    btnCancel?.addEventListener('click', (e) => {
        e.preventDefault();
        window.location.href = 'instructors-list.html';
    });

    btnReset?.addEventListener('click', (e) => {
        e.preventDefault();
        instructorForm.reset();
    });
});