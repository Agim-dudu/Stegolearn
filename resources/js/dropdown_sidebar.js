document.querySelector('#menuToggleBtn').addEventListener('click', () => {
    let sidebar = document.querySelector('#sidebar');
    sidebar.classList.toggle('translate-x-[-100%]')
    sidebar.classList.toggle('w-[0px]')
    sidebar.classList.toggle('hidden')
});

function toggleMenu(element) {
    let list = element.nextElementSibling;
    let icon = element.querySelector('ion-icon');

    list.classList.toggle('hidden');
    list.classList.toggle('opacity-100');

    if (list.classList.contains('hidden')) {
        icon.setAttribute('name', 'chevron-down-outline');
    } else {
        icon.setAttribute('name', 'chevron-up-outline');
    }
}

function handleResponsiveSidebar() {
    let sidebar = document.querySelector('#sidebar');

    if (window.innerWidth < 900) {
        sidebar.classList.add('translate-x-[-100%]', 'w-[0px]', 'hidden');
    } else {
        sidebar.classList.remove('translate-x-[-100%]', 'w-[0px]', 'hidden');
    }
}

// Jalankan saat halaman dimuat
window.addEventListener('load', handleResponsiveSidebar);

// Jalankan setiap kali jendela diubah ukurannya
window.addEventListener('resize', handleResponsiveSidebar);