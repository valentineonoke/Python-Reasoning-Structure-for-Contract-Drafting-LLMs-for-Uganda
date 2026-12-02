'use strict';

const $ = (id) => document.getElementById(id);
const roles = {
  source_audit: ['Source audit', 'Examine wording, scope and uncertainties.', '⌕'],
  issue_spotting: ['Issue spotting', 'Identify conditions without deciding outcomes.', '◈'],
  exceptions: ['Exceptions', 'Find qualifications and conflicting wording.', '◇'],
  drafting: ['Drafting', 'Suggest considerations for a human reviewer.', '✎'],
  test_design: ['Test design', 'Explore factual boundaries and unknowns.', '▦'],
  cross_references: ['Cross-references', 'Flag references present in the excerpt.', '↗']
};

function setText(id, value) { $(id).textContent = value; }
function make(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}
function displayTime(value) {
  if (!value) return 'Not yet';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? 'Unavailable' : date.toLocaleString(undefined, {dateStyle: 'medium', timeStyle: 'short'});
}
function renderRoles(names) {
  const parent = $('role-list');
  parent.replaceChildren();
  names.forEach(name => {
    const info = roles[name];
    if (!info) return;
    const card = make('article', 'role-card');
    card.append(make('span', 'role-icon', info[2]));
    const copy = make('div');
    copy.append(make('strong', '', info[0]), make('p', '', info[1]));
    card.append(copy);
    parent.append(card);
  });
}
function renderCatalog(catalog, queue, fresh) {
  const parent = $('act-list');
  parent.replaceChildren();
  const acts = catalog && Array.isArray(catalog.acts) ? catalog.acts : [];
  const queued = new Map((fresh && queue ? queue.acts : []).map(act => [act.id, act]));
  setText('catalog-count', `${acts.length} in catalog`);
  if (!acts.length) {
    parent.append(make('div', 'empty', catalog && catalog.state === 'available' ? 'No Acts have been added to the catalog yet.' : 'The catalog is unavailable or invalid. Check the workspace configuration.'));
    return;
  }
  acts.forEach(act => {
    const row = make('article', 'act-row');
    row.append(make('div', 'act-icon', '▤'));
    const copy = make('div', 'act-text');
    copy.append(make('strong', '', act.title || act.id || 'Untitled Act'));
    const detail = [act.citation, act.version_date].filter(Boolean).join('  ·  ');
    const work = queued.get(act.id);
    copy.append(make('small', '', detail + (work ? `  ·  ${work.draft_created}/${work.tasks} draft tasks` : '')));
    row.append(copy);
    let label = 'Disabled', style = '';
    if (act.enabled) {
      if (!fresh || !work) { label = 'Awaiting cycle'; style = 'pending'; }
      else if (work.status === 'draft_complete') { label = 'Drafts ready'; style = 'complete'; }
      else if (work.status === 'blocked_error') { label = 'Needs attention'; style = 'blocked'; }
      else { label = 'Pending'; style = 'pending'; }
    }
    row.append(make('span', `status-pill ${style}`, label));
    parent.append(row);
  });
}
function render(data) {
  const phases = {starting: 'Starting', running: 'Checking', waiting: 'Watching', error: 'Needs attention', stopped: 'Stopped'};
  const phase = phases[data.phase] || 'Unknown';
  const sending = data.sending_enabled === true;
  const queue = data.queue_fresh && data.queue ? data.queue : null;
  const acts = data.catalog && Array.isArray(data.catalog.acts) ? data.catalog.acts : [];
  const total = queue ? queue.acts.reduce((sum, act) => sum + act.tasks, 0) : null;
  const done = queue ? queue.acts.reduce((sum, act) => sum + act.draft_created, 0) : null;
  const blocked = queue && queue.acts.some(act => act.status === 'blocked_error');
  setText('top-status', data.phase === 'stopped' ? 'Runner stopped' : 'Workspace connected');
  $('top-dot').classList.toggle('offline', data.phase === 'error' || data.phase === 'stopped');
  setText('heading-status', `${phase} · ${sending ? 'Sending enabled' : 'Plan only'}`);
  setText('hero-mode', sending ? 'Model requests enabled' : 'Plan-only mode');
  $('hero-mode').classList.toggle('warn', sending);
  setText('hero-cycle', data.finished_at ? `Last checked ${displayTime(data.finished_at)}` : 'Waiting for first cycle');
  setText('metric-runner', phase);
  setText('metric-runner-detail', `${data.cycles} completed ${data.cycles === 1 ? 'cycle' : 'cycles'}`);
  setText('metric-acts', String(acts.filter(act => act.enabled).length));
  setText('metric-drafts', done === null ? '—' : String(done));
  setText('metric-drafts-detail', total === null ? 'Awaiting a current cycle' : `of ${total} configured tasks`);
  setText('metric-workers', String(data.workers_limit));
  setText('detail-mode', sending ? 'Model requests enabled' : 'Plan only · no sending');
  setText('detail-interval', `Every ${data.poll_seconds} seconds`);
  setText('detail-budget', `${data.max_requests} per cycle`);
  setText('detail-last', displayTime(data.finished_at));
  setText('detail-requests', queue ? String(queue.requests_attempted) : 'Unavailable');
  setText('runner-note', sending ? 'Requests may incur costs and send authorized excerpts to the configured provider.' : 'No model requests are sent. Add authorized sources and configure a provider before opting in.');
  const banner = $('error-banner');
  if (data.phase === 'error') {
    banner.textContent = 'The last cycle could not complete. Check the catalog, source permissions, configuration and output lock in the workspace; a previous queue is not shown as current.';
    banner.classList.remove('hidden');
  } else if (blocked) {
    banner.textContent = 'A draft task needs attention. Later Acts stay paused; inspect the local queue and retry failures explicitly after correcting the cause.';
    banner.classList.remove('hidden');
  } else { banner.classList.add('hidden'); }
  const enabled = acts.filter(act => act.enabled).length;
  const catalogStatus = !data.catalog || data.catalog.state !== 'available' ? 'Unavailable or invalid' :
    enabled ? `${enabled} enabled · validation occurs in runner` : 'No enabled Acts';
  const providerStatus = {
    missing_endpoint_and_model: 'Endpoint and model missing',
    missing_endpoint: 'Endpoint missing', missing_model: 'Model missing',
    invalid: 'Invalid endpoint or model', configured_unverified: 'Configured · not connection-tested'
  };
  setText('readiness-catalog', catalogStatus);
  setText('readiness-provider', providerStatus[data.provider_configuration] || 'Unavailable');
  setText('readiness-send', sending ? 'Enabled · permissions required' : 'Disabled · plan only');
  const audit = data.local_audit || {};
  const summary = audit.summary;
  setText('audit-status', ({pending: 'Waiting', running: 'Running', complete: 'Complete', error: 'Needs attention'})[audit.phase] || 'Unavailable');
  setText('audit-tasks', summary ? `${summary.tasks_completed} / ${summary.tasks_attempted}` : '—');
  setText('audit-sections', summary ? String(summary.sections_indexed) : '—');
  setText('audit-checklists', summary ? `${summary.referenced_registered_rules} rules · ${summary.referenced_registered_definitions} definitions` : '—');
  setText('audit-findings', summary ? `${summary.findings_count} / ${summary.tasks_failed}` : '—');
  setText('audit-gaps', summary ? String(summary.paraphrased_only_terms) : '—');
  renderCatalog(data.catalog, queue, !!queue);
  renderRoles(Array.isArray(data.roles) ? data.roles : []);
}
async function refresh() {
  const button = $('refresh');
  button.disabled = true;
  try {
    const response = await fetch('/api/status', {cache: 'no-store'});
    if (!response.ok) throw new Error('Status unavailable');
    render(await response.json());
  } catch (_) {
    setText('top-status', 'Disconnected');
    $('top-dot').classList.add('offline');
    setText('heading-status', 'Status unavailable');
    const banner = $('error-banner');
    banner.textContent = 'Cannot reach the workspace dashboard. The last displayed values may be out of date.';
    banner.classList.remove('hidden');
  } finally { button.disabled = false; }
}
$('refresh').addEventListener('click', refresh);
refresh();
setInterval(refresh, 10000);
