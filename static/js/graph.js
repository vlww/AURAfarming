(function () {
  const $ = (id) => document.getElementById(id);
  const COLORS = {
    scan: '#2F4A2C', crop: '#7FB073', disease: '#CE6B48', pest: '#B87A3D',
    condition: '#E0A83E', action: '#DCEFD3', soil: '#5B8FA8',
  };
  const SHAPES = { scan: 'star', crop: 'dot', disease: 'diamond', pest: 'triangle', condition: 'square', action: 'dot', soil: 'hexagon' };
  const GROUPS = [['scan', 'Scans'], ['crop', 'Crops'], ['disease', 'Diseases'], ['pest', 'Pests'], ['condition', 'Conditions'], ['action', 'Next steps'], ['soil', 'Soil']];
  const VERBS = {
    affects: 'affects', attacks: 'attacks', favors: 'favors', spreads: 'spreads',
    managed_by: 'is managed by', scanned: 'scanned', found: 'found', suggests: 'suggests',
  };

  let graph = { nodes: [], edges: [], scans: [], hubs: [] };
  let byId = {};
  let activeScan = null;
  let view = 'all';
  let network = null;

  // Build elements with textContent so labels are never treated as HTML.
  function el(tag, props = {}, children = []) {
    const node = Object.assign(document.createElement(tag), props);
    children.forEach((c) => c && node.append(c));
    return node;
  }

  function sourceLink(item) {
    if (!item.source_url) return null;
    return el('a', { className: 'graph-source', href: item.source_url, target: '_blank', rel: 'noopener', textContent: item.source_name });
  }

  function factList(title, items) {
    if (!items.length) return null;
    return el('div', { className: 'fact-block' }, [
      el('h4', { textContent: title }),
      el('ul', { className: 'fact-list' }, items),
    ]);
  }

  function describe(scan) {
    if (scan.healthy) return `${scan.crop || 'Leaf'}, healthy`;
    const names = scan.findings.map((f) => f.label).concat(scan.unknown);
    if (!names.length) return scan.kind === 'pest' ? 'No pests found' : 'No finding';
    return (scan.crop ? `${scan.crop}: ` : '') + names.join(', ');
  }

  function renderInsight() {
    const box = $('insight');
    box.replaceChildren();
    if (!activeScan) {
      box.append(
        el('h3', { textContent: 'No scans yet' }),
        el('p', { textContent: 'Scan a leaf or a crop photo and it will show up here, linked to what favors it and what to do next. You can explore the graph below in the meantime.' }),
        el('a', { className: 'btn btn-primary', href: '/disease', textContent: 'Scan a leaf' })
      );
      return;
    }
    const s = activeScan;
    box.append(
      el('div', { className: `diagnosis-headline ${s.findings.length || s.unknown.length ? 'concern' : 'clear'}`, textContent: describe(s) }),
      el('div', {
        className: 'diagnosis-subline',
        textContent: `Scan ${s.scan_id}, ${s.created_at}` + (s.confidence ? `, ${s.confidence}% confident` : ''),
      })
    );
    if (!s.findings.length && !s.unknown.length) {
      box.append(el('p', { style: 'margin-top:14px;', textContent: 'Nothing to act on. Continue routine monitoring.' }));
    }
    if (s.unknown.length) {
      box.append(el('p', { style: 'margin-top:14px;', textContent: `The graph has no facts about ${s.unknown.join(', ')} yet.` }));
    }
    s.findings.forEach((f) => {
      if (s.findings.length > 1) box.append(el('h3', { className: 'finding-title', textContent: f.label }));
      const cols = [
        factList('Why it may be here', f.reasons.map((r) => el('li', {}, [
          el('span', { className: `badge ${r.status === 'match' ? 'high' : 'moderate'}`, textContent: r.status === 'match' ? (r.simulated ? 'Matches simulated reading' : 'Matches') : 'Check this' }),
          el('span', { textContent: r.text }), sourceLink(r),
        ]))),
        factList('What to do next', f.steps.map((st) => el('li', {}, [
          el('strong', { textContent: st.label }), el('span', { textContent: st.text }), sourceLink(st),
        ]))),
        factList(s.crop ? 'Other crops at risk' : 'Crops at risk', f.at_risk.map((c) => el('li', {}, [
          el('strong', { textContent: c.label + (c.seen ? ' (you have scanned this)' : '') }),
          el('span', { textContent: c.text }), sourceLink(c),
        ]))),
      ].filter(Boolean);
      box.append(el('div', { className: 'fact-grid' }, cols));
    });
  }

  function linked(id) { return graph.edges.filter((e) => e.from === id || e.to === id); }

  function scanNodeIds(scan) {
    const root = `scan_${scan.scan_id}`;
    const ids = new Set([root]);
    linked(root).forEach((e) => ids.add(e.to));
    scan.findings.forEach((f) => linked(f.id).forEach((e) => {
      const other = e.from === f.id ? e.to : e.from;
      if (byId[other].kind !== 'scan') ids.add(other);
    }));
    if (byId.soil_now && graph.edges.some((e) => e.from === 'soil_now' && ids.has(e.to))) ids.add('soil_now');
    return ids;
  }

  function drawGraph(highlight) {
    const focus = view === 'scan' && activeScan;
    const ids = focus ? scanNodeIds(activeScan) : new Set(graph.edges.flatMap((e) => [e.from, e.to]));
    $('view-scan').setAttribute('aria-pressed', String(Boolean(focus)));
    $('view-all').setAttribute('aria-pressed', String(!focus));
    $('graph-title').textContent = focus ? `Around scan ${activeScan.scan_id}` : 'Everything in the graph';
    if (!window.vis) {
      $('graph-canvas').textContent = 'The graph drawing could not load. You can still pick items from the list.';
      return;
    }
    const onPath = new Set(highlight || []);
    const nodes = graph.nodes.filter((n) => ids.has(n.id)).map((n) => ({
      id: n.id, label: n.label, shape: SHAPES[n.kind],
      scaling: { label: { drawThreshold: n.kind === 'crop' ? 3 : 8 } },
      size: n.kind === 'crop' ? 20 : n.kind === 'scan' ? 18 : 13,
      color: { background: COLORS[n.kind], border: onPath.has(n.id) ? '#2F4A2C' : n.kind === 'action' ? '#7FB073' : COLORS[n.kind], highlight: { background: COLORS[n.kind], border: '#2F4A2C' } },
      borderWidth: onPath.has(n.id) ? 5 : 1.5,
      opacity: onPath.size && !onPath.has(n.id) ? 0.25 : 1,
      font: { color: onPath.size && !onPath.has(n.id) ? '#B9C7B3' : '#2B3A27', face: 'Mulish, sans-serif', size: focus ? 15 : n.kind === 'crop' || onPath.has(n.id) ? 46 : 20, strokeWidth: 4, strokeColor: '#F4FAF0' },
      widthConstraint: { maximum: focus ? 150 : 260 },
    }));
    const edges = graph.edges.filter((e) => ids.has(e.from) && ids.has(e.to)).map((e) => {
      const lit = onPath.has(e.from) && onPath.has(e.to);
      return {
        from: e.from, to: e.to, arrows: { to: { scaleFactor: 0.5 } }, dashes: e.confidence === 'INFERRED',
        width: lit ? 3 : 1, color: { color: lit ? '#2F4A2C' : onPath.size ? '#E3EBDF' : '#B7CBAE', highlight: '#2F4A2C' },
        label: focus ? VERBS[e.relation] : undefined,
        font: { size: 11, color: '#5C6E56', strokeWidth: 3, strokeColor: '#F4FAF0' },
      };
    });
    if (network) network.destroy();
    network = new vis.Network($('graph-canvas'), { nodes, edges }, {
      layout: { randomSeed: 7 },
      physics: { solver: 'forceAtlas2Based', forceAtlas2Based: { gravitationalConstant: focus ? -130 : -110, springLength: focus ? 130 : 110, avoidOverlap: 0.6 }, stabilization: { iterations: 400 } },
      interaction: { hover: true, zoomView: true },
    });
    network.once('stabilizationIterationsDone', () => { network.setOptions({ physics: false }); network.fit(onPath.size ? { nodes: [...onPath], maxZoomLevel: 1 } : {}); });
    network.on('selectNode', (p) => showNode(p.nodes[0]));
  }

  function showNode(id) {
    const node = byId[id];
    if (!node) return;
    $('node-select').value = id;
    const box = $('node-detail');
    box.replaceChildren(el('h3', { textContent: node.label }));
    if (node.threats && node.threats.direct.length) {
      box.append(el('p', { textContent: `Known threats: ${node.threats.direct.join(', ')}.` }));
      if (node.threats.indirect.length) box.append(el('p', { textContent: `Made worse by: ${node.threats.indirect.join(', ')}.` }));
    }
    const items = linked(id).map((e) => el('li', {}, [
      el('strong', { textContent: `${byId[e.from].label} ${VERBS[e.relation]} ${byId[e.to].label}` }),
      el('span', { textContent: e.claim }),
      e.confidence === 'INFERRED' ? el('span', { className: 'badge moderate', textContent: 'Estimated' }) : sourceLink(e),
    ]));
    box.append(items.length ? el('ul', { className: 'fact-list' }, items) : el('p', { textContent: 'No connections recorded yet.' }));
  }

  function fillSelect(select, kinds) {
    select.replaceChildren(...GROUPS.filter(([k]) => kinds.includes(k)).map(([kind, name]) => {
      const options = graph.nodes.filter((n) => n.kind === kind).sort((a, b) => a.label.localeCompare(b.label, undefined, { numeric: true }))
        .map((n) => el('option', { value: n.id, textContent: n.label }));
      return options.length ? el('optgroup', { label: name }, options) : null;
    }).filter(Boolean));
  }

  function selectScan(scan) {
    activeScan = scan;
    view = scan ? 'scan' : 'all';
    renderInsight();
    renderHistory();
    drawGraph();
    if (scan) showNode(scan.findings.length ? scan.findings[0].id : `scan_${scan.scan_id}`);
  }

  function renderHistory() {
    if (!graph.scans.length) {
      $('history').replaceChildren(el('p', { className: 'card-empty', textContent: 'Your scans will be listed here.' }));
      return;
    }
    $('history').replaceChildren(...graph.scans.map((s) => {
      const row = el('button', { type: 'button', className: 'history-row' }, [
        el('span', { className: 'stat-label', textContent: `Scan ${s.scan_id}, ${s.created_at}` }),
        el('span', { className: 'history-name', textContent: describe(s) }),
      ]);
      row.setAttribute('aria-pressed', String(s === activeScan));
      row.addEventListener('click', () => { selectScan(s); $('insight').scrollIntoView({ block: 'start' }); });
      return row;
    }));
  }

  $('view-scan').addEventListener('click', () => { view = 'scan'; drawGraph(); });
  $('view-all').addEventListener('click', () => { view = 'all'; drawGraph(); });
  $('node-select').addEventListener('change', (e) => {
    const id = e.target.value;
    showNode(id);
    if (!network) return;
    if (!network.body.data.nodes.get(id) && linked(id).length) { view = 'all'; drawGraph(); }
    if (network.body.data.nodes.get(id)) network.selectNodes([id]);
  });

  $('path-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const out = $('path-result');
    const from = $('path-from').value;
    const to = $('path-to').value;
    if (from === to) {
      out.replaceChildren(el('p', { textContent: 'Pick two different items.' }));
      return;
    }
    try {
      const res = await fetch(`/api/graph/path?${new URLSearchParams({ from, to })}`);
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      out.replaceChildren(el('ol', { className: 'fact-list' }, data.hops.map((h) => el('li', {}, [
        el('strong', { textContent: `${h.from_label} ${VERBS[h.relation]} ${h.to_label}` }),
        el('span', { textContent: h.claim }), sourceLink(h),
      ]))));
      view = 'all';
      drawGraph(data.nodes);
    } catch (err) {
      out.replaceChildren(el('p', { textContent: err.message || 'Could not trace that connection. Please try again.' }));
    }
  });

  fetch('/api/graph').then((r) => {
    if (!r.ok) throw new Error();
    return r.json();
  }).then((data) => {
    graph = data;
    byId = Object.fromEntries(data.nodes.map((n) => [n.id, n]));
    fillSelect($('node-select'), GROUPS.map(([k]) => k));
    ['path-from', 'path-to'].forEach((id) => fillSelect($(id), ['crop', 'disease', 'pest', 'condition', 'action']));
    $('path-from').value = 'leaf_wetness';
    $('path-to').value = 'potato';
    $('view-scan').disabled = !data.scans.length;
    selectScan(data.scans[0] || null);
    if (!data.scans.length) showNode('tomato');
  }).catch(() => {
    $('insight').style.display = 'none';
    $('graph-error').textContent = 'Could not load the plant graph. Refresh the page to try again.';
    $('graph-error').style.display = 'block';
  });
})();
