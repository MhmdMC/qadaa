document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".week").forEach((weekEl) => {
    const personId = weekEl.dataset.person;

    fetch(`/calendar/${personId}`)
      .then((r) => r.json())
      .then((data) => {
        renderWeek(weekEl, data);

        const wrapper = weekEl.parentElement;
        wrapper.querySelector(".left").onclick = () => {
          weekEl.dataset.week--;
          renderWeek(weekEl, data);
        };

        wrapper.querySelector(".right").onclick = () => {
          weekEl.dataset.week++;
          renderWeek(weekEl, data);
        };
      });
  });
});

function renderWeek(container, data) {
  container.innerHTML = "";

  const offset = parseInt(container.dataset.week);
  const today = new Date();

  // start of THIS week (Sunday)
  const start = new Date(today);
  start.setDate(today.getDate() - today.getDay());
  start.setDate(start.getDate() + offset * 7);

  const end = new Date(start);
  end.setDate(start.getDate() + 6);

  const label = container.parentElement.querySelector(".week-label");
  label.textContent = `${start.toLocaleDateString()} - ${end.toLocaleDateString()}`;

  const colors = ["#1e293b", "#22c55e", "#16a34a", "#15803d", "#166534"];

  // Add day headers
  const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  for (let i = 0; i < 7; i++) {
    const header = document.createElement("div");
    header.className = "day-header";
    header.textContent = days[i];
    container.appendChild(header);
  }

  for (let i = 0; i < 7; i++) {
    const d = new Date(start);
    d.setDate(start.getDate() + i);

    const key = d.toISOString().slice(0, 10);
    const value = data[key] || 0;

    const cell = document.createElement("div");
    cell.className = "day";
    cell.style.background = colors[Math.min(value, colors.length - 1)];
    cell.title = `${key}: ${value} prayers`;

    container.appendChild(cell);
  }
}
