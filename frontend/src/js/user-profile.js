(function () {
    async function updateUI() {
        const sessionData = sessionStorage.getItem("campusHubSession") || localStorage.getItem("campusHubSession");
        if (!sessionData) return;
        
        const session = JSON.parse(sessionData);
        const token = session.accessToken;

        try {
            const response = await fetch("https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/accounts/me/", {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            });

            if (!response.ok) return;

            const user = await response.json();
            
            const fullName = `${user.first_name || ''} ${user.last_name || ''}`.trim();
            document.querySelectorAll('.name, .student-name, .user-display-name').forEach(el => {
                el.innerText = fullName;
            });

            const role = session.role || "User"; 
            document.querySelectorAll('.user-display-role').forEach(el => {
                el.innerText = role;
            });

        } catch (error) {
            console.error("Error fetching user profile:", error);
        }
    }

    window.addEventListener('load', updateUI);
    updateUI();
})();