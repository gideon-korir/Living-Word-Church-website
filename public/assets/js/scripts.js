document.addEventListener('DOMContentLoaded', function() {
    // Smooth scrolling for internal links
    const links = document.querySelectorAll('a[href^="#"]');
    for (const link of links) {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            targetElement.scrollIntoView({ behavior: 'smooth' });
        });
    }

    // Feedback form submission
    const feedbackForm = document.getElementById('feedback-form');
    if (feedbackForm) {
        feedbackForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(feedbackForm);
            // Here you would typically send the form data to the server
            console.log('Feedback submitted:', Object.fromEntries(formData));
            alert('Thank you for your feedback!');
            feedbackForm.reset();
        });
    }

    // Event filtering
    const eventFilter = document.getElementById('event-filter');
    if (eventFilter) {
        eventFilter.addEventListener('input', function() {
            const filterValue = this.value.toLowerCase();
            const events = document.querySelectorAll('.event-item');
            events.forEach(event => {
                const eventName = event.textContent.toLowerCase();
                event.style.display = eventName.includes(filterValue) ? '' : 'none';
            });
        });
    }
});






document.addEventListener('DOMContentLoaded', function() {
    fetchEvents();

    // Add event
    document.getElementById('add-event-form').addEventListener('submit', function(e) {
        e.preventDefault();
        const title = document.getElementById('event-title').value;
        const date = document.getElementById('event-date').value;
        const description = document.getElementById('event-description').value;

        fetch('/api/events', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, date, description })
        })
        .then(res => res.json())
        .then(() => {
            fetchEvents();
            this.reset();
        });
    });
});

// Fetch and display events
function fetchEvents() {
    fetch('/api/events')
        .then(res => res.json())
        .then(events => {
            const tbody = document.querySelector('#events-table tbody');
            tbody.innerHTML = '';
            events.forEach(event => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${event.title}</td>
                    <td>${event.date}</td>
                    <td>${event.description}</td>
                    <td>
                        <button onclick="deleteEvent('${event._id}')">Delete</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        });
}

// Delete event
function deleteEvent(id) {
    fetch(`/api/events/${id}`, { method: 'DELETE' })
        .then(res => res.json())
        .then(() => fetchEvents());
}









