document.addEventListener('DOMContentLoaded', function () {
    var calendarEl = document.getElementById('calendar');

    var calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        locale: 'ar',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
        },
        events: '/appointments/api/calendar/appointments',

        dateClick: function (info) {
            var modal = new bootstrap.Modal(document.getElementById('bookAppointmentModal'));
            modal.show();

            // ملء التاريخ الافتراضي عند الضغط على يوم
            document.querySelector('#bookAppointmentModal input[name="start_time"]').value = info.dateStr + 'T09:00';
            document.querySelector('#bookAppointmentModal input[name="end_time"]').value = info.dateStr + 'T10:00';
        }
    });

    calendar.render();
});


// bottom-navbar ==========

document.addEventListener("DOMContentLoaded", function () {

    const toggleBtn = document.getElementById("bottomToggle");
    const menu = document.getElementById("bottomMenu");

    if (toggleBtn && menu) {
        toggleBtn.addEventListener("click", function () {
            menu.classList.toggle("show");

            // تغيير الأيقونة ☰ إلى ✖ عند الفتح
            const icon = toggleBtn.querySelector("i");
            if (menu.classList.contains("show")) {
                icon.classList.remove("fa-bars");
                icon.classList.add("fa-xmark");
            } else {
                icon.classList.remove("fa-xmark");
                icon.classList.add("fa-bars");
            }
        });
    }

});


// top-navbar

// ===== Top Navbar Toggle =====
const topToggle = document.getElementById("topToggle");
const topMenu = document.getElementById("topMenu");

if (topToggle && topMenu) {
    topToggle.addEventListener("click", function () {
        topMenu.classList.toggle("show");

        const icon = topToggle.querySelector("i");

        if (topMenu.classList.contains("show")) {
            icon.classList.remove("fa-bars");
            icon.classList.add("fa-xmark");
        } else {
            icon.classList.remove("fa-xmark");
            icon.classList.add("fa-bars");
        }
    });
}
