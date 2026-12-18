(function () {
  const canvas = document.getElementById('grafico');
  if (!canvas || !window.Chart) return;
  const { registros, metas } = window.DADOS_GRAFICO;
  let grafico;

  function desenhar(periodicidade) {
    const dados = registros.filter(r => !periodicidade || r.periodicidade === periodicidade);
    const rotulos = dados.map(r => r.data);
    const linhaMeta = (m) => ({
      label: 'Meta: ' + m.titulo,
      data: rotulos.map(() => m.valor),
      borderDash: [6, 6], borderColor: m.tipo === 'peso' ? '#1d4ed8' : '#dc2626',
      pointRadius: 0, yAxisID: m.tipo === 'peso' ? 'yPeso' : 'yGordura', borderWidth: 2,
    });
    const config = {
      type: 'line',
      data: {
        labels: rotulos,
        datasets: [
          { label: 'Peso (kg)', data: dados.map(r => r.peso), borderColor: '#2563eb', backgroundColor: '#2563eb', yAxisID: 'yPeso', tension: .25 },
          { label: '% Gordura', data: dados.map(r => r.gordura), borderColor: '#ea580c', backgroundColor: '#ea580c', yAxisID: 'yGordura', tension: .25 },
          ...metas.map(linhaMeta),
        ],
      },
      options: {
        responsive: true, maintainAspectRatio: false, interaction: { mode: 'index', intersect: false },
        scales: {
          yPeso: { position: 'left', title: { display: true, text: 'Peso (kg)' } },
          yGordura: { position: 'right', title: { display: true, text: '% Gordura' }, grid: { drawOnChartArea: false } },
        },
      },
    };
    if (grafico) grafico.destroy();
    grafico = new Chart(canvas, config);
  }

  document.getElementById('filtro').addEventListener('change', e => desenhar(e.target.value));
  desenhar('');
})();
