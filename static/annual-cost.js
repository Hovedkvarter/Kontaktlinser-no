/* Progressive enhancement: server computes every scenario with the same core.
   No network calls, global price controls, storage, tracking or clickouts. */
(() => {
  document.querySelectorAll('[data-annual-cost]').forEach(root => {
    const scenarios = JSON.parse(root.querySelector('[data-annual-data]').textContent);
    const controls = root.querySelector('.annual-cost-controls');
    const update = () => {
      const mode = root.querySelector('[data-annual-mode]').value;
      const days = root.querySelector('[data-annual-days]')?.value || '7';
      const shipping = root.querySelector('[data-annual-shipping]').value;
      const result = scenarios[`${mode}-${days}-${shipping}`];
      if (!result) return;
      root.querySelectorAll('[data-annual-field]').forEach(el => {
        el.textContent = result[el.dataset.annualField];
      });
      const saving = root.querySelector('.annual-cost-saving');
      saving.querySelector('.annual-cost-price').style.color = result.saving ? '' : '#526982';
      const body = root.querySelector('tbody');
      body.replaceChildren(...result.rows.map(row => {
        const tr = document.createElement('tr');
        const th = document.createElement('th');
        th.scope = 'row'; th.textContent = row.retailer;
        const td = document.createElement('td'); td.textContent = row.total;
        tr.append(th, td); return tr;
      }));
    };
    controls.hidden = false;
    controls.addEventListener('change', update);
  });
})();
