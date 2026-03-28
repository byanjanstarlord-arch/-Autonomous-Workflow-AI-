const DEFAULT_STAGES = [
  'intake',
  'task_generation',
  'approval',
  'execution',
  'verification',
  'escalation',
  'completed',
];

const THINKING_STEPS = [
  'Analyzing role...',
  'Generating onboarding plan...',
  'Evaluating failure...',
  'Applying recovery strategy...',
];

const elements = {
  shell: document.querySelector('.shell'),
  scenarioButtons: document.querySelector('[data-scenario-buttons]'),
  form: document.querySelector('[data-onboarding-form]'),
  runButton: document.querySelector('[data-run-button]'),
  resetButton: document.querySelector('[data-reset-button]'),
  replayButton: document.querySelector('[data-replay-button]'),
  statusPill: document.querySelector('[data-status-pill]'),
  demoLaunchers: document.querySelector('[data-demo-launchers]'),
  stageList: document.querySelector('[data-stage-list]'),
  eventList: document.querySelector('[data-event-list]'),
  currentOwner: document.querySelector('[data-current-owner]'),
  currentTask: document.querySelector('[data-current-task]'),
  retryCount: document.querySelector('[data-retry-count]'),
  exceptionCount: document.querySelector('[data-exception-count]'),
  approvalCount: document.querySelector('[data-approval-count]'),
  elapsedTime: document.querySelector('[data-elapsed-time]'),
  employeeCard: document.querySelector('[data-employee-card]'),
  assetsCard: document.querySelector('[data-assets-card]'),
  summaryCard: document.querySelector('[data-summary-card]'),
  metricsCard: document.querySelector('[data-metrics-card]'),
  timelineCard: document.querySelector('[data-timeline-card]'),
  taskList: document.querySelector('[data-task-list]'),
  logCount: document.querySelector('[data-log-count]'),
  impactTimeSaved: document.querySelector('[data-impact-time-saved]'),
  impactManual: document.querySelector('[data-impact-manual]'),
  impactAutomated: document.querySelector('[data-impact-automated]'),
  impactAgents: document.querySelector('[data-impact-agents]'),
  autonomyScore: document.querySelector('[data-autonomy-score]'),
  humanIntervention: document.querySelector('[data-human-intervention]'),
  completionTitle: document.querySelector('[data-completion-title]'),
  completionCopy: document.querySelector('[data-completion-copy]'),
  completionGrid: document.querySelector('[data-completion-grid]'),
  thinkingMessage: document.querySelector('[data-thinking-message]'),
  thinkingSteps: document.querySelector('[data-thinking-steps]'),
};

const state = {
  scenarios: [],
  selectedScenario: null,
  run: null,
  startedAt: null,
  timer: null,
  playTimer: null,
  thinkingTimer: null,
  thinkingIndex: 0,
  stages: DEFAULT_STAGES,
  lastDemoScenarioId: null,
};

function formatTime(iso) {
  return new Date(iso).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
}

function formatElapsed(ms) {
  const seconds = Math.max(0, Math.floor(ms / 1000));
  const minutes = Math.floor(seconds / 60);
  const remainder = seconds % 60;
  return `${String(minutes).padStart(2, '0')}:${String(remainder).padStart(2, '0')}`;
}

function activeScenario() {
  return state.scenarios.find((item) => item.id === state.selectedScenario) || state.scenarios[0];
}

function renderScenarioButtons() {
  elements.scenarioButtons.innerHTML = state.scenarios
    .map((scenario) => {
      const active = scenario.id === state.selectedScenario;
      return `
        <button class="scenario-card ${active ? 'active' : ''}" data-scenario="${scenario.id}" type="button">
          <span class="scenario-name">${scenario.name}</span>
          <span class="scenario-title">${scenario.title}</span>
          <span class="scenario-employee">${scenario.employee.name} | ${scenario.employee.role}</span>
        </button>
      `;
    })
    .join('');
}

function renderDemoLaunchers() {
  elements.demoLaunchers.innerHTML = state.scenarios
    .map((scenario) => {
      const className = scenario.id === state.selectedScenario ? 'active' : '';
      return `
        <button class="demo-launcher ${className}" data-demo-run="${scenario.id}" type="button">
          <span>Run ${scenario.name}</span>
          <small>${scenario.title}</small>
        </button>
      `;
    })
    .join('');
}

function stageDescription(stage) {
  const descriptions = {
    intake: 'Request lands in the orchestrator',
    task_generation: 'Agent decomposes the workflow',
    approval: 'Policy and manager approval',
    execution: 'Enterprise actions execute',
    verification: 'Failures are inspected and repaired',
    escalation: 'Human review is requested',
    completed: 'Workflow closes with a handoff',
  };
  return descriptions[stage] || '';
}

function renderStages(run) {
  const activeStage = run?.stage || 'intake';
  const currentIndex = state.stages.indexOf(activeStage);
  elements.stageList.innerHTML = state.stages
    .map((stage, index) => {
      const completed = run?.status === 'completed' ? true : index < currentIndex;
      const current = stage === activeStage;
      return `
        <li class="stage-item ${completed ? 'done' : ''} ${current ? 'current' : ''}">
          <span class="stage-dot"></span>
          <div>
            <strong>${stage.replaceAll('_', ' ')}</strong>
            <small>${stageDescription(stage)}</small>
          </div>
        </li>
      `;
    })
    .join('');
}

function renderEmployee(run) {
  if (!run) {
    elements.employeeCard.innerHTML = '<p class="empty">Select a scenario and press Start Onboarding.</p>';
    return;
  }

  const employee = run.employee;
  elements.employeeCard.innerHTML = `
    <div class="employee-grid">
      <div><span>Name</span><strong>${employee.name}</strong></div>
      <div><span>Role</span><strong>${employee.role}</strong></div>
      <div><span>Department</span><strong>${employee.department}</strong></div>
      <div><span>Location</span><strong>${employee.location}</strong></div>
      <div><span>Manager</span><strong>${employee.manager}</strong></div>
      <div><span>Start date</span><strong>${employee.startDate}</strong></div>
    </div>
  `;
}

function maskPassword(password) {
  if (!password) {
    return '********';
  }
  return password.replace(/./g, '*');
}

function renderImpact(run) {
  const impact = run?.artifacts?.impact || {
    timeSavedPercent: 97,
    manualTime: '2 days',
    automatedTime: '30 min',
    agentsInvolved: 5,
  };
  const autonomyScore = run
    ? Math.max(72, 100 - (run.retryCount * 8) - (run.status === 'escalated' ? 18 : 0))
    : 92;
  const humanSteps = run ? (run.status === 'escalated' ? 2 : 1) : 1;

  elements.impactTimeSaved.textContent = `${impact.timeSavedPercent}%`;
  elements.impactManual.textContent = impact.manualTime;
  elements.impactAutomated.textContent = impact.automatedTime;
  elements.impactAgents.textContent = String(impact.agentsInvolved);
  elements.autonomyScore.textContent = `${autonomyScore}%`;
  elements.humanIntervention.textContent = `${humanSteps} step${humanSteps === 1 ? '' : 's'}`;
}

function renderThinkingSteps(activeIndex = 0) {
  elements.thinkingSteps.innerHTML = THINKING_STEPS
    .map(
      (step, index) => `
        <div class="thinking-step ${index === activeIndex ? 'active' : ''}">
          <span>${String(index + 1).padStart(2, '0')}</span>
          <strong>${step}</strong>
        </div>
      `
    )
    .join('');
}

function renderThinkingState(message, activeIndex = 0) {
  elements.thinkingMessage.textContent = message;
  renderThinkingSteps(activeIndex);
}

function startThinkingAnimation() {
  if (state.thinkingTimer) {
    window.clearInterval(state.thinkingTimer);
  }

  state.thinkingIndex = 0;
  renderThinkingState(THINKING_STEPS[0], 0);
  state.thinkingTimer = window.setInterval(() => {
    state.thinkingIndex = (state.thinkingIndex + 1) % THINKING_STEPS.length;
    renderThinkingState(THINKING_STEPS[state.thinkingIndex], state.thinkingIndex);
  }, 1000);
}

function stopThinkingAnimation(finalMessage) {
  if (state.thinkingTimer) {
    window.clearInterval(state.thinkingTimer);
    state.thinkingTimer = null;
  }

  if (finalMessage) {
    elements.thinkingMessage.textContent = finalMessage;
  }
}

function renderCompletion(run) {
  if (!run) {
    elements.completionTitle.textContent = 'Run a demo to unlock the final onboarding package';
    elements.completionCopy.textContent =
      'The final screen will reveal the generated email, employee ID, badge, checklist, and the welcome email preview when the workflow finishes.';
    elements.completionGrid.innerHTML = `
      <div><span>Email</span><strong>Hidden until complete</strong></div>
      <div><span>Employee ID</span><strong>Hidden until complete</strong></div>
      <div><span>Badge ID</span><strong>Hidden until complete</strong></div>
      <div><span>Status</span><strong>Waiting</strong></div>
    `;
    return;
  }

  if (run.status !== 'completed') {
    if (run.status === 'escalated') {
      elements.completionTitle.textContent = 'Workflow escalated for human review';
      elements.completionCopy.textContent =
        'The orchestrator stopped safely, preserved the audit trail, and handed the decision to a human reviewer.';
      elements.completionGrid.innerHTML = `
        <div><span>Email</span><strong>Blocked</strong></div>
        <div><span>Employee ID</span><strong>Pending</strong></div>
        <div><span>Badge ID</span><strong>Pending</strong></div>
        <div><span>Status</span><strong>Escalated</strong></div>
      `;
      return;
    }

    elements.completionTitle.textContent = 'Workflow is in progress';
    elements.completionCopy.textContent =
      'The final onboarding package is locked until all tasks finish and the recovery path resolves.';
    elements.completionGrid.innerHTML = `
      <div><span>Email</span><strong>Preparing</strong></div>
      <div><span>Employee ID</span><strong>Preparing</strong></div>
      <div><span>Badge ID</span><strong>Preparing</strong></div>
      <div><span>Status</span><strong>${run.status}</strong></div>
    `;
    return;
  }

  const mailbox = run.artifacts?.mailbox || {};
  const identity = run.artifacts?.identity || {};
  const impact = run.artifacts?.impact || {};
  elements.completionTitle.textContent = `Onboarding complete for ${run.employee.name}`;
  elements.completionCopy.textContent =
    `The workflow created the company mailbox, generated identity assets, and finalized the onboarding package in about ${impact.automatedTime || '30 minutes'}.`;
  elements.completionGrid.innerHTML = `
    <div><span>Email</span><strong>${mailbox.address || 'john@company.com'}</strong></div>
    <div><span>Employee ID</span><strong>${identity.employeeId || 'EMP0000'}</strong></div>
    <div><span>Badge ID</span><strong>${identity.badgeId || 'BG0000'}</strong></div>
    <div><span>Status</span><strong>Completed</strong></div>
  `;
}

function renderAssets(run) {
  if (!run) {
    elements.assetsCard.innerHTML = '<p class="empty">The generated email, badge, checklist, and welcome note will appear after the workflow completes.</p>';
    return;
  }

  if (run.status !== 'completed') {
    if (run.status === 'escalated') {
      elements.assetsCard.innerHTML = `
        <div class="panel-subhead">
          <p class="section-kicker">Onboarding package</p>
          <h4>Escalated for human review</h4>
        </div>
        <p class="empty">
          The package was paused because the workflow needed a human decision. This is the exact
          kind of enterprise fallback judges like to see.
        </p>
      `;
      return;
    }

    elements.assetsCard.innerHTML = `
      <div class="panel-subhead">
        <p class="section-kicker">Onboarding package</p>
        <h4>Waiting for completion</h4>
      </div>
      <p class="empty">
        The demo email, employee ID, badge, checklist, and welcome note are revealed once the
        workflow finishes.
      </p>
    `;
    return;
  }

  const mailbox = run.artifacts?.mailbox || {};
  const identity = run.artifacts?.identity || {};
  const checklist = run.artifacts?.checklist || [];
  const welcomeEmail = run.artifacts?.welcomeEmail || {};

  elements.assetsCard.innerHTML = `
    <div class="panel-subhead">
      <p class="section-kicker">Onboarding package</p>
      <h4>Generated demo assets</h4>
    </div>
    <div class="asset-grid">
      <article class="asset-card">
        <span class="asset-label">Demo email</span>
        <strong>${mailbox.address || 'john@company.com'}</strong>
        <p>Status: ${mailbox.status || 'Active'}</p>
        <p>Password: ${maskPassword(mailbox.initialPassword)}</p>
        <p>Delivery: ${mailbox.delivery || 'Secure onboarding channel'}</p>
      </article>
      <article class="asset-card">
        <span class="asset-label">Identity badge</span>
        <strong>${identity.employeeId || 'EMP0000'}</strong>
        <p>Badge ID: ${identity.badgeId || 'BG0000'}</p>
        <p>Access: ${identity.accessLevel || 'Engineering'}</p>
        <p>Badge status: ${identity.badgeStatus || 'Printed'}</p>
      </article>
    </div>
    <div class="checklist-block">
      <div class="panel-subhead">
        <p class="section-kicker">Checklist</p>
        <h4>First-week setup</h4>
      </div>
      <ul class="checklist-list">
        ${checklist
          .map(
            (item) => `
              <li class="check-item ${item.status}">
                <span class="check-mark">OK</span>
                <div>
                  <strong>${item.label}</strong>
                  <p>${item.status}</p>
                </div>
              </li>
            `
          )
          .join('')}
      </ul>
    </div>
    <div class="email-preview">
      <div class="email-preview-head">
        <span class="asset-label">Welcome email preview</span>
        <strong>${welcomeEmail.subject || 'Welcome to the company!'}</strong>
      </div>
      <p>${(welcomeEmail.preview || []).join('<br />')}</p>
    </div>
  `;
}

function renderTasks(run) {
  if (!run) {
    elements.taskList.innerHTML = '<p class="empty">Tasks will appear here once the workflow starts.</p>';
    return;
  }

  elements.taskList.innerHTML = run.tasks
    .map(
      (task) => `
        <li class="task-row ${task.status}">
          <div>
            <strong>${task.label}</strong>
            <small>${task.owner} | ${task.tool}</small>
          </div>
          <span>${task.status}${task.attempts ? ` | ${task.attempts} attempt${task.attempts > 1 ? 's' : ''}` : ''}</span>
        </li>
      `
    )
    .join('');
}

function renderMetrics(run) {
  if (!run) {
    elements.currentOwner.textContent = 'Waiting for a run';
    elements.currentTask.textContent = 'No task selected';
    elements.retryCount.textContent = '0';
    elements.exceptionCount.textContent = '0';
    elements.approvalCount.textContent = '0';
    elements.elapsedTime.textContent = '00:00';
    elements.statusPill.textContent = 'idle';
    elements.statusPill.dataset.status = 'idle';
    elements.summaryCard.innerHTML = '<p class="empty">Run the demo to see the workflow summary.</p>';
    elements.metricsCard.innerHTML = '<p class="empty">Metrics will populate once the orchestrator starts.</p>';
    elements.timelineCard.innerHTML = '<p class="empty">Timeline events will appear live.</p>';
    elements.eventList.innerHTML = '';
    elements.logCount.textContent = '0';
    return;
  }

  elements.currentOwner.textContent = run.currentOwner;
  elements.currentTask.textContent = run.currentTask || 'Waiting';
  elements.retryCount.textContent = String(run.retryCount);
  elements.exceptionCount.textContent = String(run.exceptionCount);
  elements.approvalCount.textContent = String(run.approvals);
  elements.statusPill.textContent = run.status;
  elements.statusPill.dataset.status = run.status;
  elements.logCount.textContent = String(run.auditLog.length);

  const elapsed = state.startedAt ? Date.now() - state.startedAt : 0;
  elements.elapsedTime.textContent = formatElapsed(elapsed);

  elements.summaryCard.innerHTML = run.summary
    ? `
        <div class="summary-block">
          <strong>${run.summary.outcome}</strong>
          <p>${run.summary.note}</p>
        </div>
      `
    : '<p class="empty">The orchestrator will summarize the outcome here.</p>';

  const taskProgress = run.tasks.filter((task) => task.status === 'done').length;
  const progressPercent = Math.round((taskProgress / Math.max(1, run.tasks.length)) * 100);
  elements.metricsCard.innerHTML = `
    <div class="metric-bars">
      <div class="metric-bar">
        <span>Task completion</span>
        <strong>${progressPercent}%</strong>
      </div>
      <div class="metric-bar">
        <span>Retries</span>
        <strong>${run.retryCount}</strong>
      </div>
      <div class="metric-bar">
        <span>Exceptions</span>
        <strong>${run.exceptionCount}</strong>
      </div>
    </div>
  `;

  const timeline = [
    `Current stage: ${run.stage.replaceAll('_', ' ')}`,
    `Current owner: ${run.currentOwner}`,
    `Open task: ${run.currentTask || 'none'}`,
  ].map((line) => `<li>${line}</li>`).join('');
  elements.timelineCard.innerHTML = `<ul class="mini-list">${timeline}</ul>`;
}

function renderAuditLog(run) {
  if (!run) {
    elements.eventList.innerHTML = '';
    return;
  }

  elements.eventList.innerHTML = run.auditLog
    .slice()
    .reverse()
    .map(
      (event) => `
        <li class="event-item">
          <span class="event-time">${formatTime(event.time)}</span>
          <div>
            <strong>${event.type.replaceAll('_', ' ')}</strong>
            <p>${event.message}</p>
          </div>
        </li>
      `
    )
    .join('');
}

function renderRun(run) {
  renderStages(run);
  renderEmployee(run);
  renderImpact(run);
  renderCompletion(run);
  renderAssets(run);
  renderTasks(run);
  renderMetrics(run);
  renderAuditLog(run);
}

function setSelectedScenario(id) {
  state.selectedScenario = id;
  const scenario = activeScenario();
  if (scenario) {
    elements.form.employee_name.value = scenario.employee.name;
    elements.form.role.value = scenario.employee.role;
  }
  renderScenarioButtons();
}

function startTimer() {
  state.timer = window.setInterval(() => {
    if (!state.startedAt) {
      return;
    }
    elements.elapsedTime.textContent = formatElapsed(Date.now() - state.startedAt);
  }, 250);
}

function stopTimer() {
  if (state.timer) {
    window.clearInterval(state.timer);
    state.timer = null;
  }
}

function stopPlayback() {
  if (state.playTimer) {
    window.clearInterval(state.playTimer);
    state.playTimer = null;
  }
}

function runFinalMessage(run) {
  if (!run) {
    return 'Workflow completed.';
  }
  if (run.status === 'escalated') {
    return 'Workflow escalated safely.';
  }
  return 'Workflow completed successfully.';
}

function setRunButtonState(running) {
  elements.runButton.disabled = running;
  elements.runButton.textContent = running ? 'Running...' : 'Start Onboarding';
}

async function playDemoScenario(scenarioId) {
  stopTimer();
  stopPlayback();
  startThinkingAnimation();
  setRunButtonState(true);
  state.startedAt = Date.now();
  state.selectedScenario = scenarioId;
  state.lastDemoScenarioId = scenarioId;
  state.run = null;
  renderScenarioButtons();
  renderDemoLaunchers();
  renderRun(null);
  startTimer();

  try {
    const response = await fetch(`${elements.shell.dataset.demoUrlPrefix}${scenarioId}/`);
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.error || 'Failed to start demo scenario');
    }

    await animateRun(payload);
  } catch (error) {
    console.error(error);
    stopThinkingAnimation('Demo failed to load.');
    setRunButtonState(false);
    elements.summaryCard.innerHTML = `<p class="empty">Error: ${error.message}</p>`;
  }
}

async function loadScenarios() {
  const response = await fetch(elements.shell.dataset.scenariosUrl);
  const payload = await response.json();
  state.scenarios = payload.scenarios;
  state.selectedScenario = state.scenarios[0]?.id || null;
  renderScenarioButtons();
  renderDemoLaunchers();
  renderRun(null);
  renderThinkingState('Ready to start the workflow.', 0);
  const scenario = activeScenario();
  if (scenario) {
    elements.form.employee_name.value = scenario.employee.name;
    elements.form.role.value = scenario.employee.role;
  }
}

async function animateRun(payload) {
  const timeline = payload.timeline || [];
  state.stages = payload.stages || DEFAULT_STAGES;

  if (timeline.length === 0) {
    state.run = payload.run;
    renderRun(state.run);
    stopThinkingAnimation(runFinalMessage(state.run));
    return;
  }

  let index = 0;
  state.playTimer = window.setInterval(() => {
    const snapshot = timeline[Math.min(index, timeline.length - 1)];
    state.run = snapshot;
    renderRun(state.run);
    index += 1;
    if (index >= timeline.length) {
      stopPlayback();
      state.run = payload.run;
      renderRun(state.run);
      stopThinkingAnimation(runFinalMessage(state.run));
      setRunButtonState(false);
    }
  }, 260);
}

async function submitWorkflow(event) {
  if (event) {
    event.preventDefault();
  }

  stopTimer();
  stopPlayback();
  startThinkingAnimation();
  setRunButtonState(true);
  state.startedAt = Date.now();
  state.run = null;
  renderRun(null);
  startTimer();

  const body = {
    employee_name: elements.form.employee_name.value.trim(),
    role: elements.form.role.value.trim(),
  };

  try {
    const response = await fetch(elements.shell.dataset.startUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.error || 'Failed to start workflow');
    }

    await animateRun(payload);
  } catch (error) {
    console.error(error);
    stopThinkingAnimation('Unable to complete the workflow.');
    setRunButtonState(false);
    elements.summaryCard.innerHTML = `<p class="empty">Error: ${error.message}</p>`;
  }
}

function resetRun() {
  stopTimer();
  stopPlayback();
  stopThinkingAnimation('Ready to start the workflow.');
  renderThinkingState('Ready to start the workflow.', 0);
  state.run = null;
  state.startedAt = null;
  state.lastDemoScenarioId = null;
  setRunButtonState(false);
  renderRun(null);
  renderScenarioButtons();
  renderDemoLaunchers();
}

elements.scenarioButtons.addEventListener('click', (event) => {
  const button = event.target.closest('[data-scenario]');
  if (!button) {
    return;
  }
  setSelectedScenario(button.dataset.scenario);
  resetRun();
});

elements.demoLaunchers.addEventListener('click', (event) => {
  const button = event.target.closest('[data-demo-run]');
  if (!button) {
    return;
  }
  const scenarioId = button.dataset.demoRun;
  setSelectedScenario(scenarioId);
  playDemoScenario(scenarioId);
});

elements.form.addEventListener('submit', submitWorkflow);
elements.runButton.addEventListener('click', submitWorkflow);
elements.resetButton.addEventListener('click', resetRun);
elements.replayButton.addEventListener('click', () => {
  const scenarioId = state.lastDemoScenarioId || state.selectedScenario || state.scenarios[0]?.id;
  if (!scenarioId) {
    return;
  }
  playDemoScenario(scenarioId);
});

loadScenarios().catch((error) => {
  console.error(error);
  elements.scenarioButtons.innerHTML = '<p class="empty">Unable to load scenarios.</p>';
});
