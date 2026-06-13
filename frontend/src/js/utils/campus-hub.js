function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.style.position = 'fixed';
    toast.style.bottom = '20px';
    toast.style.right = '20px';
    toast.style.padding = '15px 25px';
    toast.style.backgroundColor = type === 'success' ? '#28a745' : '#dc3545';
    toast.style.color = '#fff';
    toast.style.borderRadius = '5px';
    toast.style.zIndex = '9999';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}
(function () {
    const LOGOUT_HREF = '../../pages/admin/admin-login.html';

    function showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.textContent = message;
        toast.style.cssText = `
            position: fixed; bottom: 20px; right: 20px; padding: 15px 25px; color: white;
            border-radius: 8px; font-weight: 500; z-index: 9999;
            background-color: ${type === 'success' ? '#3ab5c6' : '#ef4444'};
            box-shadow: 0 4px 6px rgba(0,0,0,0.2); transition: opacity 0.5s ease;
        `;
        document.body.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 500);
        }, 3000);
    }

    function showConfirm(message, onConfirm) {
    const overlay = document.createElement('div');
    overlay.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0,0,0,0.4); backdrop-filter: blur(4px);
        display: flex; align-items: center; justify-content: center; z-index: 9999;
    `;
    overlay.className = 'modal-animate-in';

    overlay.innerHTML = `
        <div style="background: white; padding: 30px; border-radius: 16px; text-align: center; width: 350px; 
            border: 2px solid #36A5C5; box-shadow: 0 10px 25px rgba(54, 165, 197, 0.2);">
            
            <p style="margin-bottom: 25px; font-size: 18px; color: #718ebf; font-weight: 600;">${message}</p>
            
            <button id="btnNo" style="padding: 10px 20px; margin-right: 15px; cursor: pointer; 
                background: #edf9fd; border: 1px solid #718ebf; color: #718ebf; 
                border-radius: 8px; font-weight: bold;">Cancel</button>
                
            <button id="btnYes" style="padding: 10px 20px; cursor: pointer; 
                background: #36A5C5; color: white; border: none; 
                border-radius: 8px; font-weight: bold;">Confirm</button>
        </div>
    `;
    
    document.body.appendChild(overlay);

    const closeOverlay = () => {
        overlay.classList.remove('modal-animate-in');
        overlay.classList.add('modal-animate-out');
        setTimeout(() => overlay.remove(), 300);
    };

    overlay.querySelector('#btnYes').onclick = () => { closeOverlay(); onConfirm(); };
    overlay.querySelector('#btnNo').onclick = closeOverlay;
}

    async function performApiLogout() {
        const session = JSON.parse(sessionStorage.getItem('campusHubSession') || localStorage.getItem('campusHubSession'));
        if (session && session.refreshToken) {
            try {
                await fetch('https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/logout/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${session.accessToken}`
                    },
                    body: JSON.stringify({ refresh: session.refreshToken })
                });
            } catch (error) {
                console.error('Logout API failed:', error);
            }
        }
        sessionStorage.clear();
        localStorage.clear();
        window.location.href = LOGOUT_HREF;
    }

    window.CampusHub = {
        showToast,
        showConfirm,
        performApiLogout
    };
})();