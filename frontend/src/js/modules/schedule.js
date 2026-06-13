document.addEventListener('DOMContentLoaded', () => {
    const calendarButtons = document.querySelectorAll('.calnder-btn');
    const weekHeading = document.querySelector('h6.text-capitalize.ps-3');
    const currentPage = CampusUtils.getCurrentPageName();

    calendarButtons.forEach((button) => {
        button.addEventListener('click', () => {
            if (currentPage === 'material-tree.html') {
                window.location.href = 'schedule.html';
                return;
            }

            const selectedDate = window.prompt('Enter a date (DD/MM/YYYY):', '23/10/2026');
            if (!selectedDate || !CampusUtils.validateDate(selectedDate)) {
                if (selectedDate) {
                    window.alert('Please enter a valid date in DD/MM/YYYY format.');
                }
                return;
            }

            if (weekHeading) {
                weekHeading.textContent = ` week of ${selectedDate} `;
            }
        });
    });

    document.querySelectorAll('.course-card').forEach((card) => {
        card.style.cursor = 'pointer';
        card.addEventListener('click', () => {
            const title = card.querySelector('h5')?.textContent.trim() || 'Course';
            window.alert(`${title} details will be available soon.`);
        });
    });
});
