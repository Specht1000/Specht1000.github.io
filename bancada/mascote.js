/* Simba no rodapé. Este arquivo e Simba.html devem ficar na mesma pasta. */
(() => {
  const script = document.currentScript;
  const url = new URL('Simba.html?mascote',script.src);
  if(document.getElementById('mascote-simba'))return;
  const frame = document.createElement('iframe');
  frame.id='mascote-simba';
  frame.title='Simba. Toque para fazer carinho, arraste para girar.';
  const size=Math.max(90,Math.min(290,Number(script.dataset.tamanho)||172));
  frame.style.cssText='position:fixed;left:0;bottom:2px;z-index:150;width:min('+size+'px,38vw);aspect-ratio:1/1;height:auto;border:0;background:transparent;overflow:hidden;display:block;transform-origin:50% 50%';
  frame.src=url.href;
  let x=8,side=1,moving=false,deadline=0,mode='parado',timer=0,last=0,pause=0;
  let motion=window.matchMedia('(prefers-reduced-motion: reduce)');
  function send(cmd){frame.contentWindow?.postMessage({simba:cmd},url.origin==='null'?'*':url.origin)}
  function future(cmd,delay){clearTimeout(timer);if(!motion.matches)timer=setTimeout(()=>act(cmd),delay)}
  function act(cmd){
    if(!['parado','sentar','andar','deitar','carinho'].includes(cmd))return;
    if(cmd==='carinho'){pause=performance.now()+3750;send(cmd);return}
    mode=cmd;moving=cmd==='andar';send(cmd);
    if(moving){clearTimeout(timer);deadline=performance.now()+7500}
    else if(cmd==='sentar')future('deitar',5200);
    else if(cmd==='deitar')future('andar',12400);
    else future('andar',5400)
  }
  function tick(ts){
    if(!frame.isConnected)return;
    const limit=Math.max(0,innerWidth-frame.offsetWidth-5);
    const dt=Math.max(0,Math.min((ts-last)/1000,.065));last=ts;
    if(moving && ts>pause && !document.hidden){
      x+=dt*side*frame.offsetWidth*.32;
      if(x>=limit||x<=0||ts>deadline){x=Math.min(limit,Math.max(0,x));if(x>=limit||x<=0)side=-side;act('sentar')}
    }
    x=Math.min(limit,x);
    const mirror=moving?side:1;
    frame.style.transform='translate3d('+x+'px,0,0) scaleX('+mirror+')';
    requestAnimationFrame(tick)
  }
  addEventListener('message',e=>{if(e.source===frame.contentWindow&&e.data?.simbaPet===true)pause=performance.now()+3700});
  frame.addEventListener('load',()=>{act('parado');requestAnimationFrame(tick)},{once:true});
  window.mascoteSimba={acao:act,remover(){clearTimeout(timer);frame.remove()}};
  document.body.appendChild(frame)
})();
