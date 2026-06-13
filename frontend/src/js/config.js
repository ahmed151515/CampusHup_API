const ctx = document.getElementById('myChart').getContext('2d');

const gradientBlue = ctx.createLinearGradient(0, 400, 0, 0);
gradientBlue.addColorStop(0, '#817AF3');
gradientBlue.addColorStop(0.48, '#74B0FA');
gradientBlue.addColorStop(1, '#79D0F1');

const gradientGreen = ctx.createLinearGradient(0, 0, 0, 400);
gradientGreen.addColorStop(0, '#46A46C');
gradientGreen.addColorStop(0.48, '#51CC5D');
gradientGreen.addColorStop(1, '#57DA65');

const labels = ['2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', '2026'];

const data = {
    labels: labels,
    datasets: [
        {
            label: 'Semester 1',
            data: [75, 95, 50, 45, 50, 35, 85, 55, 55, 45],
            backgroundColor: gradientBlue,
            borderRadius: 5,
            borderSkipped: false,
            barPercentage: 0.6,
            categoryPercentage: 0.5
        },
        {
            label: 'Semester 2',
            data: [55, 52, 65, 50, 52, 48, 55, 48, 50, 50],
            backgroundColor: gradientGreen,
            borderRadius: 5,
            borderSkipped: false,
            barPercentage: 0.6,
            categoryPercentage: 0.5
        }
    ]
};

const config = {
    type: 'bar',
    data: data,
    options: {
        responsive: true,
        plugins: {
            legend: {
                display: false
            }
        },
        scales: {
            y: {
                beginAtZero: true,
                max: 100,
                ticks: {
                    stepSize: 20,
                    callback: function(value) {
                        return value + "%";
                    }
                },
                grid: {
                    drawBorder: false,
                    color: 'rgba(208, 211, 217, 1)'
                }
            },
            x: {
                grid: {
                    display: false
                }
            }
        }
    }
};

const myChart = new Chart(ctx, config);






const radialCtx = document.getElementById('radialChart').getContext('2d');


const blueGrad = radialCtx.createLinearGradient(0, 0, 0, 300);
blueGrad.addColorStop(0, 'rgba(120, 200, 243, 1)');
blueGrad.addColorStop(0.5, 'rgba(120, 181, 245, 1)');
blueGrad.addColorStop(0.75, 'rgba(124, 156, 245, 1)');
blueGrad.addColorStop(1, 'rgba(129, 124, 244, 1)');

const greenGrad = radialCtx.createLinearGradient(0, 0, 0, 300);
greenGrad.addColorStop(0, 'rgba(84, 211, 97, 1)');
greenGrad.addColorStop(0.84, 'rgba(64, 160, 74, 1)');
greenGrad.addColorStop(1, 'rgba(43, 109, 50, 0.86)');

const radialData = {
    datasets: [
        {
            data: [80, 20],
            backgroundColor: [blueGrad, 'rgba(239, 239, 239, 1)'],
            borderWidth: 0,
            borderRadius: 40,
            circumference: 360,
            cutout: '65%',
        },
        {
            data: [68, 32],
            backgroundColor: [greenGrad, 'rgba(239, 239, 239, 1)'],
            borderWidth: 0,
            borderRadius: 40,
            circumference: 360,
            cutout: '50%',
            weight: 0.65,
        }
    ]
};

const radialConfig = {
    type: 'doughnut',
    data: radialData,
    options: {
        responsive: true,
        maintainAspectRatio: false,
        layout: {
            padding: 25
        },
        plugins: {
            legend: { display: false },
            tooltip: { enabled: false }
        },
    }
};

new Chart(radialCtx, radialConfig);