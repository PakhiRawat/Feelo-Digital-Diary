// DONUT
new Chart(document.getElementById('donutChart'), {
    type: 'doughnut',
    data: {
        labels: labels,
        datasets: [{
            data: values,
            backgroundColor: ['#6C63FF','#A29BFE','#74B9FF','#55EFC4','#FAB1A0']
        }]
    }
});

// LINE
new Chart(document.getElementById('lineChart'), {
    type: 'line',
    data: {
        labels: lineLabels,
        datasets: [{
            label: 'Emotion Trend',
            data: lineValues,
            borderColor: '#6C63FF',
            fill: true
        }]
    }
});

// HEATMAP
const heatmap = document.getElementById("heatmap");
heatmapValues.forEach((val, i) => {
    let box = document.createElement("div");
    box.className = "heatmap-box";
    box.style.background = `rgba(108,99,255,${Math.min(val,1)})`;
    heatmap.appendChild(box);
});

// FULL CALENDAR
document.addEventListener('DOMContentLoaded', function () {
    const calendarEl = document.getElementById('calendar');

    if (calendarEl) {
        const calendar = new FullCalendar.Calendar(calendarEl, {
            initialView: 'dayGridMonth',
            height: 380,   // FIX HEIGHT (important)
            expandRows: true,
            headerToolbar: {
                left: 'prev,next',
                center: 'title',
                right: ''
            }
        });
        calendar.render();
    }
});

// TODO
const input = document.getElementById("todoInput");
const list = document.getElementById("todoList");

input.addEventListener("keypress", function(e){
    if(e.key==="Enter"){
        let li=document.createElement("li");
        li.innerText=input.value;
        list.appendChild(li);
        input.value="";
    }
});