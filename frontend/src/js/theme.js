document.getElementById('theme-toggle').addEventListener('click', function() {
    const isDark = document.body.classList.toggle('dark-mode');
    localStorage.setItem('darkMode', isDark);

    const icon = this.querySelector('.theme-icon');
    icon.style.transition = 'transform 0.5s ease';
    icon.style.transform = 'rotate(180deg)';
    
    setTimeout(() => {
        icon.style.transform = 'rotate(0deg)';
    }, 500);
});