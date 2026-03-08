/**
 * Carrier Selection Agent — Main Application
 * Handles tab navigation, data loading, and rendering for all views.
 */

document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

// ─── State ──────────────────────────────────────────────────────────────────
let dashboardData = null;
let lanesData = null;
let currentLane = null;

// ─── Init ───────────────────────────────────────────────────────────────────
async function initApp() {
    setupNavigation();
    setupChat();

    try {
        await loadDashboard();
        document.getElementById('loading-screen').classList.add('hidden');
    } catch (err) {
        console.error('Init error:', err);
        document.getElementById('loading-screen').innerHTML =
            '<p style="color:#f43f5e">Failed to connect to API. Ensure backend is running on port 8000.</p>';
    }
}

// ─── Navigation ─────────────────────────────────────────────────────────────
function setupNavigation() {
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.tab;
            document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(`tab-${target}`).classList.add('active');

            // Load tab data
            if (target === 'rankings' && !lanesData) loadLanes();
            if (target === 'simulator') loadSimulator();
        });
    });
}

// ─── Dashboard Tab ──────────────────────────────────────────────────────────
async function loadDashboard() {
    dashboardData = await api.getDashboard();
    renderKPIs(dashboardData.kpis);
    renderDashboardCharts(dashboardData);
    renderTopCarriers(dashboardData.top_carriers);
}

function renderKPIs(kpis) {
    const container = document.getElementById('kpi-container');
    container.innerHTML = `
        <div class="kpi-card">
            <div class="kpi-label">Total Carriers</div>
            <div class="kpi-value">${kpis.total_carriers}</div>
            <div class="kpi-sub">Active in network</div>
        </div>
        <div class="kpi-card green">
            <div class="kpi-label">Avg On-Time</div>
            <div class="kpi-value">${kpis.avg_on_time}%</div>
            <div class="kpi-sub">Delivery rate</div>
        </div>
        <div class="kpi-card amber">
            <div class="kpi-label">Avg Cost</div>
            <div class="kpi-value">₹${kpis.avg_cost_per_kg}</div>
            <div class="kpi-sub">Per kilogram</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Active Lanes</div>
            <div class="kpi-value">${kpis.total_lanes}</div>
            <div class="kpi-sub">${kpis.total_shipments.toLocaleString()} shipments</div>
        </div>
        <div class="kpi-card green">
            <div class="kpi-label">Avg Rating</div>
            <div class="kpi-value">${kpis.avg_rating}/5</div>
            <div class="kpi-sub">Customer satisfaction</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Active Bids</div>
            <div class="kpi-value">${kpis.active_bids}</div>
            <div class="kpi-sub">Current round</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Avg Score</div>
            <div class="kpi-value">${kpis.avg_composite_score}</div>
            <div class="kpi-sub">Composite (0–100)</div>
        </div>
    `;
}

function renderDashboardCharts(data) {
    // Tier Distribution
    const tiers = data.tier_distribution;
    createDoughnutChart('chart-tiers',
        Object.keys(tiers), Object.values(tiers));

    // Score Distribution
    const scores = data.score_distribution;
    createBarChart('chart-scores',
        Object.keys(scores),
        [{ label: 'Carriers', data: Object.values(scores) }]);

    // Monthly Trend
    const trend = data.monthly_trend.sort((a, b) => a.period.localeCompare(b.period));
    createLineChart('chart-trend',
        trend.map(t => t.period),
        [
            { label: 'On-Time %', data: trend.map(t => t.otd), borderColor: '#10b981' },
            { label: 'Avg Cost ₹/kg', data: trend.map(t => t.avg_cost), borderColor: '#f59e0b' },
        ]);

    // Carrier Type Distribution
    const types = data.type_distribution;
    createDoughnutChart('chart-types',
        Object.keys(types), Object.values(types));
}

function renderTopCarriers(carriers) {
    const tbody = document.getElementById('top-carriers-body');
    tbody.innerHTML = carriers.map((c, i) => `
        <tr>
            <td><strong>#${i + 1}</strong></td>
            <td><strong>${c.name}</strong></td>
            <td>${getScoreBadge(c.composite_score)}</td>
            <td>${c.on_time_rate}%</td>
            <td>₹${c.avg_price_per_kg}</td>
            <td>⭐ ${c.avg_rating}</td>
        </tr>
    `).join('');
}

// ─── Lane Rankings Tab ──────────────────────────────────────────────────────
async function loadLanes() {
    const data = await api.getLanes();
    lanesData = data.lanes;
    renderLaneSelector(lanesData);
}

function renderLaneSelector(lanes) {
    const sel = document.getElementById('lane-select');
    sel.innerHTML = '<option value="">Select a lane...</option>' +
        lanes.map(l =>
            `<option value="${l.lane_id}">${l.origin} → ${l.destination} (${l.distance_km} km) — ${l.active_carriers} carriers, ${l.active_bids} bids</option>`
        ).join('');

    sel.addEventListener('change', async () => {
        if (sel.value) {
            currentLane = sel.value;
            await loadLaneRanking(sel.value);
        }
    });

    // Auto-select first lane
    if (lanes.length > 0) {
        sel.value = lanes[0].lane_id;
        currentLane = lanes[0].lane_id;
        loadLaneRanking(lanes[0].lane_id);
    }
}

async function loadLaneRanking(laneId) {
    const container = document.getElementById('ranking-results');
    container.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>Loading rankings...</p></div>';

    const data = await api.getLaneRanking(laneId);
    renderRankingResults(data);
}

function renderRankingResults(data) {
    const container = document.getElementById('ranking-results');

    if (!data.ranked_carriers || data.ranked_carriers.length === 0) {
        container.innerHTML = '<div class="empty-state"><div class="icon">📭</div><h3>No ranking data</h3></div>';
        return;
    }

    const header = data.origin ? `<div class="section-header" style="margin-bottom:16px">
        <div class="section-title">🚛 ${data.origin} → ${data.destination}</div>
        <div class="section-subtitle">${data.distance_km} km • ${data.total_evaluated} carriers evaluated</div>
    </div>` : '';

    const cards = data.ranked_carriers.map(c => `
        <div class="rank-card rank-${c.rank}" onclick="showCarrierDetail('${c.carrier_id}', '${data.lane_id}')">
            <div class="rank-number">#${c.rank}</div>
            <div class="rank-info">
                <h3>${c.name}</h3>
                <div class="rank-meta">
                    <span>${c.type}</span>
                    <span>${getTierBadge(c.tier)}</span>
                    <span>${c.total_shipments} shipments</span>
                </div>
            </div>
            <div class="rank-scores">
                <div class="mini-score">
                    <div class="label">Score</div>
                    <div class="value" style="color:${getScoreColor(c.composite_score)}">${c.composite_score}</div>
                </div>
                <div class="mini-score">
                    <div class="label">On-Time</div>
                    <div class="value">${c.on_time_rate}%</div>
                </div>
                <div class="mini-score">
                    <div class="label">Cost/kg</div>
                    <div class="value">₹${c.avg_price_per_kg}</div>
                </div>
                <div class="mini-score">
                    <div class="label">Rating</div>
                    <div class="value">⭐ ${c.avg_rating}</div>
                </div>
            </div>
            <div>
                ${getScoreBadge(c.composite_score)}
            </div>
        </div>
    `).join('');

    container.innerHTML = header + '<div class="rank-list">' + cards + '</div>';

    // Render radar chart for top 3
    if (data.ranked_carriers.length >= 2) {
        renderRankingRadar(data.ranked_carriers.slice(0, 3));
    }
}

function renderRankingRadar(carriers) {
    const radarDiv = document.getElementById('ranking-radar');
    radarDiv.style.display = 'block';
    createRadarChart('chart-ranking-radar',
        ['Cost', 'Reliability', 'Performance', 'Experience', 'Compliance'],
        carriers.map(c => ({
            label: c.name.split(' ')[0],
            data: [c.cost_score, c.reliability_score, c.performance_score, c.experience_score, c.compliance_score],
        }))
    );
}

function showCarrierDetail(carrierId, laneId) {
    // Ask the agent about this carrier
    const carrier = dashboardData?.top_carriers?.find(c => c.carrier_id === carrierId);
    const name = carrier?.name || carrierId;
    openChat();
    sendChatMessage(`Explain ${name}'s score`);
}

// ─── Award Simulator Tab ────────────────────────────────────────────────────
let simulatorLoaded = false;

async function loadSimulator() {
    if (simulatorLoaded) return;
    simulatorLoaded = true;
    setupSliders();
    await runSimulation();
}

function setupSliders() {
    const sliders = ['cost', 'reliability', 'performance', 'experience', 'compliance'];
    sliders.forEach(name => {
        const slider = document.getElementById(`w-${name}`);
        const display = document.getElementById(`w-${name}-val`);
        if (slider && display) {
            slider.addEventListener('input', () => {
                display.textContent = slider.value + '%';
            });
        }
    });
}

function getWeightsFromSliders() {
    return {
        cost: parseInt(document.getElementById('w-cost')?.value || 25) / 100,
        reliability: parseInt(document.getElementById('w-reliability')?.value || 30) / 100,
        performance: parseInt(document.getElementById('w-performance')?.value || 20) / 100,
        experience: parseInt(document.getElementById('w-experience')?.value || 10) / 100,
        compliance: parseInt(document.getElementById('w-compliance')?.value || 15) / 100,
    };
}

async function runSimulation() {
    const resultsDiv = document.getElementById('simulator-results');
    resultsDiv.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>Running simulation...</p></div>';

    const weights = getWeightsFromSliders();

    try {
        const data = await api.getRecommendations({
            weights,
            max_allocation_pct: 0.40,
            min_carriers_per_lane: 2,
        });
        renderSimulatorResults(data);
    } catch (err) {
        resultsDiv.innerHTML = '<div class="empty-state"><div class="icon">⚠️</div><h3>Simulation failed</h3><p>' + err.message + '</p></div>';
    }
}

function renderSimulatorResults(data) {
    const resultsDiv = document.getElementById('simulator-results');
    const s = data.summary;

    // Summary cards
    const summaryHTML = `
        <div class="award-summary">
            <div class="kpi-card green">
                <div class="kpi-label">Cost Savings</div>
                <div class="kpi-value">${s.total_savings_pct}%</div>
                <div class="kpi-sub">₹${formatCurrency(s.total_savings_amount)} saved</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Lanes Optimized</div>
                <div class="kpi-value">${s.lanes_processed}</div>
                <div class="kpi-sub">In procurement round</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Avg Carrier Score</div>
                <div class="kpi-value">${s.avg_carrier_score}</div>
                <div class="kpi-sub">Of allocated carriers</div>
            </div>
            <div class="kpi-card amber">
                <div class="kpi-label">Baseline Cost</div>
                <div class="kpi-value">₹${formatCurrency(s.total_baseline_cost)}</div>
                <div class="kpi-sub">Monthly procurement</div>
            </div>
            <div class="kpi-card green">
                <div class="kpi-label">Optimized Cost</div>
                <div class="kpi-value">₹${formatCurrency(s.total_recommended_cost)}</div>
                <div class="kpi-sub">With AI allocation</div>
            </div>
        </div>
    `;

    // Lane allocations
    const allocationColors = ['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#f43f5e', '#a855f7'];
    const lanesHTML = data.lane_allocations.map(lane => {
        const barSegments = lane.allocations.map((a, i) =>
            `<div class="segment" style="width:${a.allocation_pct}%; background:${allocationColors[i % allocationColors.length]}" title="${a.name}: ${a.allocation_pct}%"></div>`
        ).join('');

        const rows = lane.allocations.map((a, i) => `
            <tr>
                <td><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${allocationColors[i % allocationColors.length]};margin-right:6px"></span>${a.name}</td>
                <td>${getScoreBadge(a.composite_score)}</td>
                <td>₹${a.bid_price_per_kg}/kg</td>
                <td>${a.allocation_pct}%</td>
                <td>₹${formatCurrency(a.monthly_cost)}</td>
            </tr>
        `).join('');

        return `
            <div class="award-lane">
                <div class="award-lane-header">
                    <div class="award-lane-title">🚛 ${lane.origin} → ${lane.destination}</div>
                    <span class="savings-badge">💰 ${lane.cost_savings_pct}% savings</span>
                </div>
                <div class="allocation-bar">${barSegments}</div>
                <table class="alloc-table">
                    <thead><tr><th>Carrier</th><th>Score</th><th>Bid</th><th>Share</th><th>Monthly Cost</th></tr></thead>
                    <tbody>${rows}</tbody>
                </table>
            </div>
        `;
    }).join('');

    resultsDiv.innerHTML = summaryHTML + lanesHTML;
}

// ─── Agent Chat ─────────────────────────────────────────────────────────────
let chatOpen = false;

function setupChat() {
    const toggle = document.getElementById('agent-toggle');
    const close = document.getElementById('chat-close');
    const input = document.getElementById('chat-input');
    const send = document.getElementById('chat-send');

    toggle.addEventListener('click', () => openChat());
    close.addEventListener('click', () => closeChat());

    send.addEventListener('click', () => {
        const q = input.value.trim();
        if (q) { sendChatMessage(q); input.value = ''; }
    });

    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const q = input.value.trim();
            if (q) { sendChatMessage(q); input.value = ''; }
        }
    });

    // Quick ask buttons
    document.querySelectorAll('.quick-ask-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            sendChatMessage(btn.dataset.q);
        });
    });
}

function openChat() {
    chatOpen = true;
    document.getElementById('chat-window').classList.add('open');
    document.getElementById('agent-toggle').classList.add('has-chat');
    document.getElementById('chat-input').focus();
}

function closeChat() {
    chatOpen = false;
    document.getElementById('chat-window').classList.remove('open');
    document.getElementById('agent-toggle').classList.remove('has-chat');
}

async function sendChatMessage(question) {
    openChat();
    const messages = document.getElementById('chat-messages');

    // User message
    messages.innerHTML += `<div class="chat-msg user">${escapeHtml(question)}</div>`;

    // Typing indicator
    messages.innerHTML += `<div class="chat-msg bot typing-msg"><div class="typing-indicator"><span></span><span></span><span></span></div></div>`;
    messages.scrollTop = messages.scrollHeight;

    try {
        const result = await api.askAgent(question);
        // Remove typing indicator
        const typingMsg = messages.querySelector('.typing-msg');
        if (typingMsg) typingMsg.remove();

        // Bot response - render markdown-like formatting
        const formatted = formatAgentResponse(result.answer);
        messages.innerHTML += `<div class="chat-msg bot">${formatted}</div>`;
    } catch (err) {
        const typingMsg = messages.querySelector('.typing-msg');
        if (typingMsg) typingMsg.remove();
        messages.innerHTML += `<div class="chat-msg bot" style="color:#f43f5e">Error: ${err.message}</div>`;
    }

    messages.scrollTop = messages.scrollHeight;
}

function formatAgentResponse(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>')
        .replace(/• /g, '&bull; ')
        .replace(/\|(.+)\|/g, (match) => {
            // Simple table rendering
            return match;
        });
}

// ─── Helpers ────────────────────────────────────────────────────────────────
function getScoreBadge(score) {
    const cls = score >= 70 ? 'high' : (score >= 50 ? 'mid' : 'low');
    return `<span class="score-badge ${cls}">${score}</span>`;
}

function getTierBadge(tier) {
    const cls = tier === 'Preferred' ? 'preferred' : (tier === 'Approved' ? 'approved' : 'under-review');
    return `<span class="tier-badge ${cls}">${tier}</span>`;
}

function getScoreColor(score) {
    if (score >= 70) return '#34d399';
    if (score >= 50) return '#fbbf24';
    return '#fb7185';
}

function formatCurrency(amount) {
    if (amount >= 10000000) return (amount / 10000000).toFixed(1) + 'Cr';
    if (amount >= 100000) return (amount / 100000).toFixed(1) + 'L';
    if (amount >= 1000) return (amount / 1000).toFixed(1) + 'K';
    return amount.toFixed(0);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
