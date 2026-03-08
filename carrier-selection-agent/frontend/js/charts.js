/**
 * Chart utilities — Chart.js wrapper functions with consistent dark theme styling
 */

// Color palette for charts
const CHART_COLORS = [
    '#6366f1', '#8b5cf6', '#a855f7', '#06b6d4', '#10b981',
    '#f59e0b', '#f43f5e', '#ec4899', '#14b8a6', '#3b82f6',
    '#e879f9', '#fbbf24', '#34d399', '#818cf8', '#fb923c',
];

const CHART_DEFAULTS = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            labels: {
                color: '#94a3b8',
                font: { family: 'Inter', size: 11 },
                padding: 16,
                usePointStyle: true,
                pointStyleWidth: 8,
            },
        },
        tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.95)',
            titleColor: '#f1f5f9',
            bodyColor: '#94a3b8',
            borderColor: 'rgba(148, 163, 184, 0.12)',
            borderWidth: 1,
            padding: 12,
            titleFont: { family: 'Inter', weight: '600' },
            bodyFont: { family: 'Inter', size: 12 },
            cornerRadius: 8,
            displayColors: true,
        },
    },
    scales: {
        x: {
            ticks: { color: '#64748b', font: { family: 'Inter', size: 11 } },
            grid: { color: 'rgba(148, 163, 184, 0.06)' },
        },
        y: {
            ticks: { color: '#64748b', font: { family: 'Inter', size: 11 } },
            grid: { color: 'rgba(148, 163, 184, 0.06)' },
        },
    },
};

// Store chart instances for cleanup
const chartInstances = {};

function destroyChart(id) {
    if (chartInstances[id]) {
        chartInstances[id].destroy();
        delete chartInstances[id];
    }
}

function createDoughnutChart(canvasId, labels, data, title = '') {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId)?.getContext('2d');
    if (!ctx) return;

    chartInstances[canvasId] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data,
                backgroundColor: CHART_COLORS.slice(0, data.length),
                borderWidth: 0,
                hoverOffset: 8,
            }],
        },
        options: {
            ...CHART_DEFAULTS,
            cutout: '65%',
            scales: {},
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: title ? { display: true, text: title, color: '#f1f5f9', font: { family: 'Inter', size: 14, weight: '600' } } : { display: false },
            },
        },
    });
}

function createBarChart(canvasId, labels, datasets, title = '') {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId)?.getContext('2d');
    if (!ctx) return;

    chartInstances[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: datasets.map((ds, i) => ({
                ...ds,
                backgroundColor: ds.backgroundColor || CHART_COLORS[i] + '99',
                borderColor: ds.borderColor || CHART_COLORS[i],
                borderWidth: 1,
                borderRadius: 6,
            })),
        },
        options: {
            ...CHART_DEFAULTS,
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: title ? { display: true, text: title, color: '#f1f5f9', font: { family: 'Inter', size: 14, weight: '600' } } : { display: false },
            },
        },
    });
}

function createLineChart(canvasId, labels, datasets, title = '') {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId)?.getContext('2d');
    if (!ctx) return;

    chartInstances[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: datasets.map((ds, i) => ({
                ...ds,
                borderColor: ds.borderColor || CHART_COLORS[i],
                backgroundColor: (ds.borderColor || CHART_COLORS[i]) + '15',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 3,
                pointHoverRadius: 6,
                pointBackgroundColor: ds.borderColor || CHART_COLORS[i],
            })),
        },
        options: {
            ...CHART_DEFAULTS,
            plugins: {
                ...CHART_DEFAULTS.plugins,
                title: title ? { display: true, text: title, color: '#f1f5f9', font: { family: 'Inter', size: 14, weight: '600' } } : { display: false },
            },
        },
    });
}

function createRadarChart(canvasId, labels, datasets) {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId)?.getContext('2d');
    if (!ctx) return;

    chartInstances[canvasId] = new Chart(ctx, {
        type: 'radar',
        data: {
            labels,
            datasets: datasets.map((ds, i) => ({
                ...ds,
                borderColor: CHART_COLORS[i],
                backgroundColor: CHART_COLORS[i] + '20',
                borderWidth: 2,
                pointBackgroundColor: CHART_COLORS[i],
                pointRadius: 4,
                pointHoverRadius: 6,
            })),
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: CHART_DEFAULTS.plugins.legend,
                tooltip: CHART_DEFAULTS.plugins.tooltip,
            },
            scales: {
                r: {
                    angleLines: { color: 'rgba(148, 163, 184, 0.1)' },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    pointLabels: { color: '#94a3b8', font: { family: 'Inter', size: 11 } },
                    ticks: { display: false },
                    suggestedMin: 0,
                    suggestedMax: 100,
                },
            },
        },
    });
}

function createHorizontalBarChart(canvasId, labels, data, title = '') {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId)?.getContext('2d');
    if (!ctx) return;

    const colors = data.map(v => v >= 70 ? '#10b981' : (v >= 50 ? '#f59e0b' : '#f43f5e'));

    chartInstances[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                data,
                backgroundColor: colors.map(c => c + '66'),
                borderColor: colors,
                borderWidth: 1,
                borderRadius: 4,
            }],
        },
        options: {
            ...CHART_DEFAULTS,
            indexAxis: 'y',
            plugins: {
                ...CHART_DEFAULTS.plugins,
                legend: { display: false },
                title: title ? { display: true, text: title, color: '#f1f5f9', font: { family: 'Inter', size: 14, weight: '600' } } : { display: false },
            },
            scales: {
                x: { ...CHART_DEFAULTS.scales.x, max: 100 },
                y: { ...CHART_DEFAULTS.scales.y },
            },
        },
    });
}
