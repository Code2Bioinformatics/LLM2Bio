(() => {
  'use strict';
  const stage = document.querySelector('#demo-t38');
  if (!stage || stage.dataset.readyT38) return;
  stage.dataset.readyT38 = 'true';

  // T38, Fig. 6 and extended data E55. Original section, 73-example condition.
  // Local maps adapted from A. Causer, SpaMTP, doi:10.5281/zenodo.17246900 (CC BY 4.0).
  // Registered spot/pixel coordinates. Each ramp spans the map's 5th–95th percentiles.
  // Rows = [origin and destination centroids (%), 10 scaled RNA panel changes,
  //         3 peaks with [reading 1, reading 2, measurement] encoded U/D].
  const pairs = [
    [[30.551,55.969,26.898,55.958],[1.85,1.58,1.63,2.04,-2.11,0.8,0.84,1.81,3.13,-0.04],["UUU","UUU","UUU"]],
    [[81.838,82.498,78.185,82.486],[0.07,0.24,0.99,0.99,2.53,1.07,-1.82,-0.97,-0.31,-1.28],["DDD","DDD","DDD"]],
    [[70.878,82.463,74.532,82.475],[0.65,1.05,-0.33,-0.1,-0.83,-0.97,-1.12,0.61,1.78,1.82],["DUD","UUU","UUD"]],
    [[59.759,63.596,56.106,63.584],[0.84,-0.44,0.4,0.03,-1.87,1.03,0.22,-0.91,1.17,0.62],["UUD","UUU","UUU"]],
    [[74.372,63.643,70.718,63.631],[0.79,0.56,-0.33,-0.15,0.22,1.09,-0.67,-0.05,-0.44,-1.45],["UUD","UUU","UUD"]],
    [[70.93,59.865,74.583,59.877],[0.21,-1.09,0.87,0.22,-0.95,0.26,-2.35,1.69,0.36,0.19],["UUU","UUU","UUU"]],
    [[49.087,82.237,52.613,82.405],[1.05,-0.14,-0.85,1.48,0.94,-0.19,2.05,-0.28,-0.99,2.01],["DDU","DDU","DDU"]],
    [[41.705,59.772,45.358,59.783],[0.17,0.39,-0.17,-1.59,-0.61,-0.02,0.0,-0.91,0.65,0.49],["DDD","UUD","UUD"]],
    [[70.735,56.098,74.389,56.11],[-0.92,-0.46,-1.32,-1.3,0.35,1.51,0.86,-0.16,-2.17,-3.55],["DDD","DDU","DDD"]],
    [[78.236,59.889,81.89,59.901],[2.85,2.79,-0.45,-3.11,-0.57,2.58,0.98,-0.58,6.31,2.29],["DDD","UUU","DDD"]],
    [[81.661,71.199,78.007,71.187],[-0.79,-2.46,3.44,5.34,-0.81,-0.94,1.15,-0.75,1.19,0.55],["UUU","DDD","UUU"]],
    [[59.919,82.428,56.266,82.417],[-0.29,-0.88,1.15,-0.05,0.13,0.61,1.55,0.88,1.08,-0.07],["DDU","DDD","DDU"]],
    [[63.429,56.075,67.082,56.087],[-1.08,-0.07,-0.77,0.31,0.88,-0.95,1.39,0.66,0.48,0.29],["DDD","DDD","DDD"]],
    [[52.418,78.637,48.765,78.626],[-0.06,0.6,0.0,-1.67,0.03,0.95,-0.02,1.68,-0.5,0.18],["DDU","UUU","UUU"]],
    [[56.3,67.351,59.953,67.363],[-0.04,-0.56,0.82,0.24,-0.19,0.23,0.79,2.28,-0.05,0.11],["UUU","DDU","DDD"]],
    [[63.412,63.608,67.065,63.62],[1.29,0.48,-0.2,0.34,0.0,-0.19,-1.24,-0.86,-0.05,0.18],["UUD","UUD","UUD"]],
    [[23.245,55.946,19.592,55.934],[0.84,0.05,-0.4,-2.56,0.14,-0.44,-0.06,1.04,0.75,0.75],["DDD","UUD","DDD"]],
    [[59.776,56.063,56.123,56.052],[0.08,-0.31,0.33,-2.61,-2.17,0.93,0.54,0.22,0.09,0.21],["UUD","UUU","UUD"]],
    [[59.742,71.128,56.089,71.117],[-1.37,-1.66,-1.47,-2.93,0.72,-3.55,-1.14,-1.1,-4.57,-1.51],["DDD","DDD","DDD"]],
    [[81.59,89.672,78.168,90.019],[1.3,0.2,-0.87,0.81,-1.46,-1.77,0.59,-2.67,1.34,2.45],["DDU","UUU","UUU"]],
    [[38.034,67.292,34.381,67.281],[-0.39,0.23,-0.53,1.95,-0.56,-0.3,0.45,0.32,-0.3,0.03],["UUU","DUD","UUU"]],
    [[59.707,86.194,56.054,86.182],[-3.47,0.44,0.13,-0.65,-2.62,1.27,-0.1,-0.39,-3.86,-0.03],["UUU","DDD","UUU"]],
    [[37.857,55.993,34.204,55.981],[-1.28,-0.61,-0.38,-0.25,0.8,-0.94,-0.58,-0.31,-0.56,-2.36],["DDD","DDU","DDD"]],
    [[67.277,59.854,63.624,59.842],[0.39,0.84,-0.34,-0.44,-0.71,0.45,1.36,-0.55,-1.05,0.0],["UUU","UUD","UUU"]],
    [[41.476,71.07,45.129,71.082],[0.47,-0.59,0.74,0.63,0.63,-1.7,-0.8,0.25,0.97,0.47],["DDD","DDD","DDD"]],
    [[41.493,63.538,45.147,63.549],[0.27,-0.18,0.91,-0.31,-0.77,0.34,0.68,0.78,0.92,0.38],["UUU","UUU","UUU"]],
    [[48.8,63.561,52.453,63.573],[-0.89,0.08,-0.17,2.18,-2.28,0.18,0.06,1.09,-0.22,-0.09],["UUU","UUU","UUD"]],
    [[74.514,90.008,70.861,89.996],[-0.6,-0.45,-0.22,0.77,-0.44,1.73,0.92,-0.07,-0.86,-0.36],["UUU","DDD","DDD"]],
    [[74.337,78.708,70.684,78.696],[-0.59,-0.63,2.51,2.88,-2.38,0.12,0.25,0.81,1.8,0.69],["UUU","UUU","UUU"]],
    [[59.971,59.83,56.317,59.819],[0.01,-0.27,0.25,-1.96,-1.14,0.15,1.58,-0.21,0.31,-0.18],["DDD","UUU","UUD"]],
    [[52.664,59.807,49.011,59.795],[0.13,-0.23,0.17,-0.83,0.88,-0.32,1.31,0.16,0.02,0.76],["DDD","DDU","DDU"]],
    [[74.549,74.942,70.896,74.931],[-0.26,-0.31,-0.26,0.7,-0.84,-1.83,0.71,-0.97,-1.5,-0.54],["DUU","UDU","UUU"]],
    [[34.402,70.689,37.823,71.058],[0.06,0.99,0.25,1.61,-1.74,-1.46,0.56,0.24,0.96,-0.22],["UUU","UUU","UUU"]],
    [[81.626,86.264,77.973,86.252],[-0.26,-0.12,0.82,0.35,2.69,0.24,0.21,0.55,-0.37,-0.7],["DDD","DDU","DDU"]],
    [[81.872,67.433,78.219,67.422],[-0.06,-0.57,2.45,4.63,-0.33,-0.76,1.35,-0.02,1.37,3.23],["UUU","UUU","UDD"]],
    [[81.644,78.732,77.99,78.72],[0.28,0.36,-1.66,0.63,-0.86,0.04,-0.13,-0.41,0.64,0.38],["UUU","UUU","UUD"]],
    [[59.725,78.661,56.072,78.65],[-0.12,-0.69,-0.39,0.19,-1.03,0.6,0.24,-1.19,-0.16,0.1],["UUU","UUU","UUU"]],
    [[52.435,71.105,48.782,71.093],[-0.19,0.22,-0.31,0.41,-0.27,0.98,-1.14,0.3,-0.48,-0.01],["UUU","UUU","UUU"]],
    [[41.67,74.837,45.323,74.849],[1.59,-0.68,1.68,-1.17,2.09,0.61,0.82,-1.1,0.38,1.66],["DDU","DDU","DDD"]],
    [[67.208,89.984,63.555,89.973],[-0.56,-1.42,1.55,3.15,0.8,-0.44,0.3,-1.0,0.37,-0.36],["UUU","DDU","DDD"]],
    [[78.202,74.954,81.855,74.966],[1.2,1.69,-0.77,-1.54,-2.47,0.04,-1.43,0.51,0.86,0.6],["UUD","UUU","UUD"]],
    [[63.361,86.205,67.014,86.217],[-0.19,2.16,0.13,1.1,-1.2,-1.18,-0.68,1.38,-0.01,0.94],["UUU","UUU","UUU"]],
    [[78.025,63.655,81.678,63.666],[-0.02,2.63,-3.13,-3.44,0.99,0.88,-1.05,-1.25,1.07,-1.68],["DDD","DDD","DDD"]],
    [[67.048,71.152,63.395,71.14],[-0.55,-0.68,0.28,0.07,0.06,0.14,-1.37,-0.46,0.55,-0.82],["DDU","DDU","UUD"]],
    [[63.572,82.44,67.225,82.452],[0.42,2.26,-1.24,-0.75,-0.17,-0.67,-2.03,0.07,1.38,-0.41],["DDD","UUU","UUU"]],
    [[30.745,59.737,27.092,59.725],[-0.39,0.17,0.23,-0.11,0.58,1.23,-0.87,-0.13,-0.68,0.05],["DDU","DDD","UUD"]],
    [[78.042,56.122,81.695,56.133],[3.14,2.63,1.3,-0.2,-0.55,6.86,1.07,0.39,6.91,2.09],["UUU","UUU","UUU"]],
    [[59.936,74.896,56.283,74.884],[-0.62,-1.47,-0.62,-1.72,-0.84,-3.11,-0.31,-0.61,-2.24,-1.87],["DDU","DDU","DDU"]],
    [[67.26,67.386,63.606,67.375],[-0.19,-0.55,-0.24,-0.76,0.09,0.58,0.8,-0.06,-0.11,-0.27],["DDU","DDU","DDD"]],
    [[74.566,67.41,70.913,67.398],[0.67,0.01,0.25,-0.16,0.01,-0.66,-0.36,-0.17,0.45,-0.72],["UUD","UUD","UUD"]],
    [[41.688,67.304,45.341,67.316],[-0.52,0.73,0.03,-0.47,0.4,-0.28,0.33,0.26,0.48,0.06],["DDD","DDD","DDD"]],
    [[41.51,56.005,45.163,56.017],[-0.04,0.25,-0.33,-0.97,-0.01,0.77,-0.33,-0.85,0.47,-0.4],["DDD","DDU","UUD"]],
    [[48.977,74.86,52.63,74.872],[0.16,-0.56,-0.02,-0.45,-0.34,0.14,0.57,1.01,-0.22,-0.24],["UUD","DUU","DUD"]],
    [[67.243,74.919,63.589,74.907],[0.42,-0.17,-0.46,-0.57,-0.64,0.24,0.84,0.02,-0.43,-0.51],["UUU","UUD","UUU"]],
    [[38.051,59.76,34.398,59.748],[-0.25,0.02,-0.09,0.02,-0.49,-0.56,0.19,-0.63,0.13,0.0],["DDU","UUD","UUD"]],
    [[48.817,56.028,52.47,56.04],[-0.55,-0.81,0.03,-0.1,-0.36,-0.06,-0.41,1.06,0.22,0.05],["UUU","DDD","UUU"]],
    [[52.647,67.34,48.994,67.328],[0.1,-0.11,-0.29,0.06,0.17,-0.07,-0.27,1.36,-0.14,-0.23],["DDD","DDD","DDU"]],
    [[74.32,86.241,70.667,86.229],[-0.04,-0.23,0.14,-0.59,-0.05,-0.17,0.77,0.08,0.01,0.27],["DDD","DDU","DDU"]],
    [[74.354,71.175,70.701,71.164],[0.01,-0.14,0.09,-0.38,-0.78,-0.48,0.39,0.13,-0.7,0.57],["UUD","UUU","UUD"]],
    [[63.378,78.673,67.031,78.685],[-0.21,0.02,-0.85,0.01,0.17,1.03,-0.28,0.03,0.04,-0.02],["UDU","DDD","DDD"]],
    [[37.84,63.526,34.187,63.514],[-0.38,0.14,-0.13,0.56,-0.77,-0.63,0.13,0.67,-0.14,-0.32],["UUU","UUD","UUU"]]
  ];
  const panels = [
    ['Neuron', 'Snap25 Syp Syt1 Rbfox3 Tubb3 Map2'],
    ['Excitatory', 'Slc17a7 Camk2a Gria1 Gria2 Slc17a6 Neurod6'],
    ['Inhibitory', 'Gad1 Gad2 Slc32a1 Slc6a1 Pvalb Sst'],
    ['Striatum', 'Ppp1r1b Rgs9 Gpr88 Drd1 Drd2 Adcy5'],
    ['Myelin', 'Mbp Plp1 Mog Mag Mobp Cnp'],
    ['Astrocyte', 'Aqp4 Gfap Aldoc Slc1a2 Slc1a3 S100b'],
    ['Microglia', 'Aif1 C1qa C1qb C1qc Cx3cr1 P2ry12'],
    ['Vessel', 'Pecam1 Cldn5 Kdr Flt1 Slco1a4 Cdh5'],
    ['Glycolysis', 'Gapdh Ldha Eno1 Pkm Pgk1 Pgam1'],
    ['Respiration', 'Ndufa1 Ndufb8 Uqcrb Cox5a Cox6c Atp5a1']
  ];

  const find = selector => stage.querySelector(selector);
  const all = selector => Array.from(stage.querySelectorAll(selector));
  const controls = all('[data-t38-layer]');
  const maps = all('.t38-map');
  const select = find('select');
  const toggle = find('.t38-toggle');
  const range = find('input[type="range"]');
  const status = find('.t38-status');
  const calls = all('.t38-calls b');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let index = 0;
  let playing = !reduced.matches;
  let inView = false;
  let timer;

  const rows = panels.map(([name, genes]) => {
    const row = document.createElement('div');
    row.className = 't38-row';
    row.setAttribute('role', 'listitem');
    row.title = genes;
    row.innerHTML = '<span></span><i aria-hidden="true"><em></em></i><b></b>';
    row.firstChild.textContent = name;
    find('.t38-rows').append(row);
    return row;
  });

  function showMap(map, n) {
    Array.from(map.querySelectorAll('img')).forEach((image, i) => {
      image.setAttribute('aria-hidden', String(n !== i));
    });
  }

  function showLayer(n) {
    showMap(maps[0], n);
    controls.forEach((button, i) => button.setAttribute('aria-pressed', String(n === i)));
    find('.t38-rna strong').textContent = n === 2 ? 'Histology' : 'Spatial RNA';
    find('.t38-rna .t38-scale').hidden = n === 2;
    find('.t38-note').textContent = [
      'Snap25 is one of six genes in the neuron panel.',
      'Mbp is one of six genes in the myelin panel.',
      'H&E shows the tissue for context.'
    ][n] + ' The model read ten RNA changes in a table.';
    rows.forEach((row, i) => row.classList.toggle('t38-marker', (n === 0 && i === 0) || (n === 1 && i === 4)));
  }

  const crosshairs = maps.map(map => {
    const pin = document.createElement('div');
    pin.setAttribute('aria-hidden', 'true');
    pin.className = 't38-pin';
    pin.innerHTML = '<i></i><i></i><span></span>';
    map.append(pin);
    return pin;
  });

  function render() {
    const [xy, changes, results] = pairs[index];
    const [a, b, c, d] = xy;
    const directions = results[Number(select.value)];
    const id = 'E' + String(index + 1).padStart(2, '0');
    const words = Array.from(directions, ch => ch === 'U' ? 'Higher' : 'Lower');
    const reading = id + ', m/z ' + select.selectedOptions[0].textContent +
      '. LLM run 1 ' + words[0] + ', LLM run 2 ' + words[1] + ', measured ' + words[2] + '.';
    find('.t38-id b').textContent = id;
    range.value = index + 1;
    range.style.setProperty('--value', (100 * index / (pairs.length - 1)) + '%');
    range.setAttribute('aria-valuetext', reading);
    if (!playing) status.textContent = reading;
    crosshairs.forEach(pin => {
      const blocks = pin.children;
      blocks[0].style.left = a + '%';
      blocks[0].style.top = b + '%';
      blocks[1].style.left = c + '%';
      blocks[1].style.top = d + '%';
      blocks[2].style.left = ((a + c) / 2) + '%';
      blocks[2].style.top = ((b + d) / 2) + '%';
      blocks[2].textContent = c > a ? 'A → B' : 'B ← A';
    });
    rows.forEach((row, i) => {
      const v = changes[i];
      row.dataset.sign = v < 0 ? 'negative' : 'positive';
      row.querySelector('em').style.transform = 'scaleX(' + v / 7 + ')';
      row.lastChild.textContent = (v > 0 ? '+' : '') + v.toFixed(2).replace('-', '−');
    });
    calls.forEach((label, i) => {
      label.dataset.sign = directions[i] === 'U' ? 'positive' : 'negative';
      label.textContent = (directions[i] === 'U' ? '↑ ' : '↓ ') + words[i];
    });
  }

  function run() {
    clearInterval(timer);
    toggle.dataset.playing = String(playing);
    toggle.setAttribute('aria-label', playing ? 'Pause pairs' : 'Play pairs');
    if (playing && inView && !document.hidden) {
      timer = setInterval(() => {
        index = (index + 1) % pairs.length;
        render();
      }, 4200);
    }
  }

  function stop() {
    playing = false;
    run();
  }

  function choose(n) {
    stop();
    index = (n + pairs.length) % pairs.length;
    render();
  }

  // Clicking either view selects the nearest tested pair. The slider offers the same
  // navigation by keyboard, including at the narrowest mobile width.
  maps.forEach(map => {
    map.addEventListener('click', event => {
      const rect = map.getBoundingClientRect();
      let best = Infinity;
      let pos = index;
      pairs.forEach(([[a,b,c,d]], n) => {
        const x = (a+c) * rect.width / 200;
        const y = (b+d) * rect.height / 200;
        const distance = Math.hypot(event.clientX - rect.left - x, event.clientY - rect.top - y);
        if (distance < best) {
          pos = n;
          best = distance;
        }
      });
      choose(pos);
    });
  });
  controls.forEach((btn, n) => btn.addEventListener('click', () => {
    stop();
    showLayer(n);
  }));
  select.addEventListener('change', () => {
    stop();
    showMap(maps[1], Number(select.value));
    render();
  });
  all('[data-t38-step]').forEach(btn => btn.addEventListener('click', () => {
    choose(index + Number(btn.dataset.t38Step));
  }));
  range.addEventListener('input', () => choose(Number(range.value) - 1));
  range.addEventListener('pointerdown', stop);
  toggle.addEventListener('click', () => {
    playing = !playing;
    run();
  });
  if (reduced.addEventListener) reduced.addEventListener('change', () => {
    if (reduced.matches) stop();
  });
  document.addEventListener('visibilitychange', run);
  showLayer(0);
  showMap(maps[1], Number(select.value));
  render();
  run();
  if ('IntersectionObserver' in window) {
    const watcher = new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting;
      run();
    }, {threshold: 0.1});
    watcher.observe(stage);
  } else {
    inView = true;
    run();
  }
})();
