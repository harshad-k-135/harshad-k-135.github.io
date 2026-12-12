/* Self-contained teaching models; no network requests or measured claims. */
document.querySelectorAll('[data-component]').forEach(el => {
  const kind=el.dataset.component, out=el.querySelector('.lab-output'), controls=el.querySelectorAll('input,select'), result=el.querySelector('output');
  function draw() {
    if(kind==='throughput') {
      const decode=el.querySelector('select').value==='decode';
      const rows=decode?[['SPARK serial',50.29],['SPARK tuned',111.18],['llama.cpp',121.65]]:[['SPARK serial',6969],['SPARK tuned',839],['llama.cpp',144]];
      const max=Math.max(...rows.map(x=>x[1]));
      out.innerHTML=rows.map(([name,n])=>`<div class="barrow"><span>${name}</span><span class="bar" style="width:${n/max*100}%"></span><strong>${n.toLocaleString()}</strong></div>`).join('')+`<p class="caption">${decode?'Higher throughput is better.':'Lower latency is better.'}</p>`;
    }
    if(kind==='prefill') {
      const n=Number(controls[0].value); result.textContent=` ${n} prompt units`;
      out.innerHTML=`<div class="diagram"><span>Prefill: ${'■ '.repeat(n)}</span><span>Decode: ① → ② → ③</span></div>`;
    }
    if(kind==='hierarchy') {
      const descriptions={'Registers':'Private to a thread; very fast access, with a limited per-thread budget.','Shared memory':'On-chip storage shared by threads in a block; explicit reuse can reduce global memory traffic.','L2 cache':'A hardware-managed cache shared across the GPU; reuse depends on access patterns.','Device memory':'Off-chip memory holds model weights and activations; high capacity and bandwidth, but greater latency.'};
      out.textContent=descriptions[controls[0].value];
    }
    if(kind==='matrix') {
      const A=[[1,2],[3,4]],B=[[5,6],[7,8]],i=Number(controls[0].value)-1,j=Number(controls[1].value)-1;
      out.textContent=`A = [[1, 2], [3, 4]]; B = [[5, 6], [7, 8]]. C${i+1}${j+1} = ${A[i][0]} × ${B[0][j]} + ${A[i][1]} × ${B[1][j]} = ${A[i][0]*B[0][j]+A[i][1]*B[1][j]}.`;
    }
    if(kind==='tiling') {
      const t=Number(controls[0].value)-1;result.textContent=` Tile ${t+1}`;
      out.innerHTML='<div class="tile-grid" aria-label="Four by four output cells">'+Array.from({length:16},(_,i)=>{const active=Math.floor(i/8)*2+Math.floor((i%4)/2)===t;return `<span class="${active?'active':''}">${Math.floor(i/4)+1},${i%4+1}${active?' •':''}</span>`}).join('')+'</div>';
    }
    if(kind==='convolution') {
      const patch=[1,2,1,2,4,2,1,2,1], kernels={identity:[0,0,0,0,1,0,0,0,0],blur:Array(9).fill(1/9),edge:[-1,-1,-1,-1,8,-1,-1,-1,-1]},k=kernels[controls[0].value],sum=patch.reduce((a,x,i)=>a+x*k[i],0);
      out.textContent=`Patch [1, 2, 1; 2, 4, 2; 1, 2, 1]. Kernel [${k.map(v=>Number(v.toFixed(3))).join(', ')}]. Output = ${Number(sum.toFixed(3))}.`;
    }
    if(kind==='quantization') {
      const x=Number(el.querySelector('.value').value),bits=Number(el.querySelector('.bits').value),levels=2**bits,step=2/(levels-1),q=-1+Math.round((x+1)/step)*step;
      out.textContent=`Input ${x.toFixed(2)} → ${q.toFixed(4)} using ${levels} levels; absolute error ${Math.abs(x-q).toFixed(4)}.`;
    }
    if(kind==='fourier') {
      const frequency=Number(controls[0].value),canvas=el.querySelector('canvas'),ctx=canvas.getContext('2d');result.textContent=` ${frequency} cycles`;
      ctx.clearRect(0,0,600,160);ctx.strokeStyle=getComputedStyle(el).color;ctx.lineWidth=2;ctx.beginPath();
      for(let x=0;x<600;x++){const phase=x/600*2*Math.PI,y=80-35*(Math.sin(phase*2)+.5*Math.sin(phase*frequency));x?ctx.lineTo(x,y):ctx.moveTo(x,y)}ctx.stroke();
    }
    if(kind==='agents') out.innerHTML=`<div class="diagram"><span>Question</span> → <span>Retrieve</span> → <span>Rank</span> → <span>Synthesize</span>${controls[0].checked?' → <span>Review sources</span>':''} → <span>Report</span></div>`;
  }
  controls.forEach(c=>{c.addEventListener('input',draw);c.addEventListener('change',draw)});draw();
});
