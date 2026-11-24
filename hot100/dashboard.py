"""本地仪表盘页面（单文件 HTML/CSS/JS，无外部依赖）。"""
from __future__ import annotations

PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hot100 训练台</title>
<style>
:root{
  --bg:#0a1120; --panel:#101b2e; --panel2:#0d1728; --line:#1e2e4a;
  --text:#e8effa; --muted:#8ea3c0; --dim:#61748f;
  --teal:#2dd4bf; --teal-d:#0f766e; --amber:#f5b64a; --red:#f87171;
  --green:#4ade80; --blue:#60a5fa; --shadow:0 18px 50px rgba(0,0,0,.35);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  background:
    radial-gradient(900px 500px at 12% -10%, rgba(45,212,191,.10), transparent 60%),
    radial-gradient(800px 460px at 100% 0%, rgba(96,165,250,.08), transparent 55%),
    var(--bg);
  color:var(--text);
  font-family:"Microsoft YaHei UI","Segoe UI",system-ui,-apple-system,sans-serif;
  min-height:100vh; font-size:14px;
}
button,input,select,textarea{font-family:inherit}
button{cursor:pointer}
.hidden{display:none!important}
.wrap{max-width:1180px;margin:0 auto;padding:22px 22px 60px}
.top{display:flex;align-items:flex-end;justify-content:space-between;gap:18px;margin-bottom:18px}
.brand{font-size:23px;font-weight:800;letter-spacing:2px}
.brand span{color:var(--teal);font-weight:600;letter-spacing:6px;margin-left:6px;font-size:15px}
.brand small{display:block;color:var(--dim);font-size:11px;letter-spacing:1px;font-weight:400;margin-top:5px}
.topright{display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:flex-end}
.chip{background:rgba(45,212,191,.08);border:1px solid rgba(45,212,191,.28);color:#a7f3d0;
  border-radius:99px;padding:5px 12px;font-size:12px;white-space:nowrap}
.chip.dim{background:#131f33;border-color:var(--line);color:var(--muted)}
.iconbtn{background:#16233a;border:1px solid var(--line);color:var(--muted);border-radius:9px;
  padding:7px 12px;font-size:12px}
.iconbtn:hover{color:var(--text);border-color:#2d435f}
.warn{background:rgba(245,182,74,.08);border:1px solid rgba(245,182,74,.3);color:#fcd9a0;
  border-radius:12px;padding:11px 14px;font-size:12.5px;line-height:1.7;margin-bottom:16px}
.main{display:grid;grid-template-columns:1.55fr 1fr;gap:16px;align-items:start}
@media (max-width:940px){.main{grid-template-columns:1fr}.right{order:-1}}
.panel{background:linear-gradient(180deg,rgba(19,31,50,.92),rgba(14,24,40,.92));
  border:1px solid var(--line);border-radius:15px;box-shadow:var(--shadow)}
.pad{padding:16px 18px}
.statgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
.stat{background:var(--panel2);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.stat b{display:block;font-size:21px;letter-spacing:.5px}
.stat span{color:var(--dim);font-size:11.5px}
.progressline{margin-top:2px}
.pbar{height:7px;background:#0a1526;border:1px solid #1a2a45;border-radius:99px;overflow:hidden}
.pbar i{display:block;height:100%;background:linear-gradient(90deg,#14b8a6,#2dd4bf);border-radius:99px;
  transition:width .5s ease}
.pmeta{display:flex;justify-content:space-between;color:var(--dim);font-size:11px;margin-top:6px}
.sect-head{display:flex;align-items:center;justify-content:space-between;margin:2px 0 6px}
.sect-head h2{font-size:14px;margin:0;letter-spacing:1px;font-weight:700}
.sect-head span{color:var(--dim);font-size:11.5px}
.items{display:flex;flex-direction:column;gap:7px;margin-top:10px}
.item{display:grid;grid-template-columns:52px 14px 1fr auto;gap:10px;align-items:center;
  padding:11px 12px;border-radius:11px;border:1px solid transparent;background:#0d1728;
  cursor:pointer;transition:.15s}
.item:hover{background:#122036;border-color:#223752}
.item.sel{border-color:rgba(45,212,191,.55);background:linear-gradient(90deg,rgba(45,212,191,.10),rgba(13,23,40,.9))}
.item.done{opacity:.62}
.item.doing{box-shadow:inset 3px 0 0 var(--teal)}
.item.expired{opacity:.42}
.time{font-variant-numeric:tabular-nums;color:#c3d3e8;font-size:12px;line-height:1.4}
.time span{display:block;color:var(--dim);font-size:10.5px}
.dot{width:8px;height:8px;border-radius:99px;background:#314865;justify-self:center}
.dot.done{background:var(--green)} .dot.doing{background:var(--teal);box-shadow:0 0 0 4px rgba(45,212,191,.13)}
.dot.unfinished{background:var(--red)}
.ititle{font-size:13.5px;font-weight:600;display:flex;align-items:baseline;gap:7px}
.ititle em{font-style:normal;color:var(--dim);font-size:11px;font-weight:400}
.isub{color:var(--dim);font-size:11px;margin-top:3px;line-height:1.5}
.pill{border-radius:99px;padding:3px 9px;font-size:10.5px;white-space:nowrap;border:1px solid transparent}
.pill.muted{color:#8296b1;background:#142237;border-color:#203350}
.pill.live{color:#99f6e4;background:rgba(45,212,191,.1);border-color:rgba(45,212,191,.35)}
.pill.ok{color:#bbf7d0;background:rgba(74,222,128,.1);border-color:rgba(74,222,128,.3)}
.pill.warn{color:#fde68a;background:rgba(245,182,74,.1);border-color:rgba(245,182,74,.32)}
.pill.bad{color:#fecaca;background:rgba(248,113,113,.1);border-color:rgba(248,113,113,.3)}
.pill.info{color:#bfdbfe;background:rgba(96,165,250,.1);border-color:rgba(96,165,250,.3)}
.timer{padding:18px}
.kicker{color:var(--teal);font-size:10.5px;letter-spacing:2px}
.timer h2{font-size:19px;margin:6px 0 3px;line-height:1.35}
.timer .meta{color:var(--dim);font-size:11.5px}
.thead{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
.clock{display:flex;align-items:baseline;gap:8px;margin:18px 0 8px;font-variant-numeric:tabular-nums}
.clock b{font-size:40px;letter-spacing:1px;font-weight:700;line-height:1}
.clock span{color:var(--dim);font-size:12px}
.clock.over b{color:var(--red)}
.tbar{height:8px;background:#0a1526;border:1px solid #1a2a45;border-radius:99px;overflow:hidden}
.tbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#0d9488,#2dd4bf);transition:width .6s}
.tbar.over i{background:linear-gradient(90deg,#b91c1c,#f87171)}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:15px}
.btn{border:1px solid var(--line);background:#16233a;color:#d7e3f4;border-radius:9px;
  padding:8px 13px;font-size:12px;transition:.15s}
.btn:hover{border-color:#33506f;background:#1a2b45}
.btn.primary{background:var(--teal-d);border-color:#14b8a6;color:#f0fdfa;font-weight:700}
.btn.primary:hover{background:#0d9488}
.btn.danger{background:rgba(248,113,113,.12);border-color:rgba(248,113,113,.35);color:#fecaca}
.btn.ghost{background:transparent}
.btn:disabled{opacity:.4;cursor:not-allowed}
.tip{color:var(--dim);font-size:11.5px;line-height:1.7}
.donebox{margin-top:14px;background:rgba(74,222,128,.06);border:1px solid rgba(74,222,128,.22);
  border-radius:10px;padding:10px 12px;font-size:12px;color:#c8f7d8;line-height:1.7}
.donebox b{color:#eafff1}
.side{display:flex;flex-direction:column;gap:16px}
.recent{padding:15px 17px}
.rrow{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px dashed #1b2a43;font-size:12px}
.rrow:last-child{border-bottom:0}
.rrow .t{color:#c9d8ec}
.rrow .m{color:var(--dim);font-size:11px;white-space:nowrap}
.empty{color:var(--dim);font-size:12.5px;padding:14px 2px;line-height:1.8}
footer{margin-top:22px;color:#4f637e;font-size:11px;line-height:1.8;text-align:center}
/* modal */
.overlay{position:fixed;inset:0;background:rgba(4,8,16,.72);backdrop-filter:blur(3px);
  display:flex;align-items:flex-start;justify-content:center;padding:5vh 18px;z-index:50;overflow:auto}
.modal{width:min(760px,100%);background:#0f1a2d;border:1px solid #263a58;border-radius:16px;
  box-shadow:0 30px 80px rgba(0,0,0,.55);animation:pop .18s ease}
.modal.wide{width:min(940px,100%)}
@keyframes pop{from{transform:translateY(8px);opacity:.5}to{transform:none;opacity:1}}
.mhead{display:flex;align-items:center;justify-content:space-between;padding:15px 20px;border-bottom:1px solid var(--line)}
.mhead h3{margin:0;font-size:15px;letter-spacing:.5px}
.mclose{background:transparent;border:0;color:var(--dim);font-size:20px;line-height:1;padding:2px 6px}
.mclose:hover{color:var(--text)}
.mbody{padding:18px 20px 20px}
.md{line-height:1.85;font-size:13.5px;color:#d3e0f0}
.md h1{font-size:20px;margin:0 0 12px}
.md h2{font-size:14px;color:var(--teal);margin:22px 0 8px;letter-spacing:.5px}
.md p{margin:8px 0}
.md ul{margin:8px 0;padding-left:20px}
.md ol{margin:8px 0;padding-left:20px}
.md li{margin:4px 0}
.md code{background:#0a1423;border:1px solid #1d2e48;border-radius:5px;padding:1px 5px;
  font-family:Consolas,"Cascadia Mono",monospace;font-size:12px;color:#a5f3ec}
.md pre{background:#081120;border:1px solid #1b2b45;border-radius:10px;padding:12px 14px;
  overflow:auto;font-size:12.5px;line-height:1.6}
.md pre code{background:none;border:0;padding:0;color:#d6e6f8}
.md a{color:var(--teal)}
.code{background:#081120;border:1px solid #1b2b45;border-radius:10px;padding:13px 15px;
  overflow:auto;font-family:Consolas,"Cascadia Mono",monospace;font-size:12.3px;line-height:1.62;
  color:#d6e6f8;max-height:52vh;white-space:pre}
.gate{background:rgba(245,182,74,.07);border:1px solid rgba(245,182,74,.28);color:#fde2b3;
  border-radius:11px;padding:12px 14px;font-size:12.5px;line-height:1.8;margin-bottom:14px}
.gate b{color:#ffedc7}
.opt{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}
.opt label{flex:1 1 150px;border:1px solid var(--line);border-radius:10px;padding:10px 12px;
  cursor:pointer;background:#0c1626;font-size:12.5px}
.opt label:hover{border-color:#2d4a6b}
.opt input{margin-right:6px;accent-color:#14b8a6}
.opt small{display:block;color:var(--dim);font-size:10.5px;margin-top:3px;line-height:1.5}
.field{margin:11px 0}
.field label{display:block;color:var(--muted);font-size:11.5px;margin-bottom:5px}
.field input,.field textarea,.field select{width:100%;background:#0a1526;border:1px solid #223553;
  color:var(--text);border-radius:9px;padding:9px 11px;font-size:12.5px;outline:none}
.field input:focus,.field textarea:focus{border-color:#2f6f68}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.check{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--muted);margin:9px 0}
.check input{accent-color:#14b8a6}
.mfoot{display:flex;justify-content:flex-end;gap:9px;margin-top:16px}
.res{border:1px solid var(--line);border-radius:9px;padding:9px 12px;margin:7px 0;font-size:12px}
.reshead{display:flex;justify-content:space-between;gap:10px;align-items:center}
.res.ok{border-color:rgba(74,222,128,.3);background:rgba(74,222,128,.05)}
.res.bad{border-color:rgba(248,113,113,.3);background:rgba(248,113,113,.05)}
.res pre{white-space:pre-wrap;color:var(--dim);font-size:11px;margin:6px 0 0;max-height:160px;overflow:auto}
.editor{width:100%;height:46vh;min-height:280px;background:#081120;color:#d9e8fb;
  border:1px solid #223553;border-radius:10px;padding:13px 15px;outline:none;resize:vertical;
  font-family:Consolas,"Cascadia Mono",monospace;font-size:13px;line-height:1.65;
  tab-size:4;white-space:pre;overflow:auto}
.editor:focus{border-color:#2f6f68;box-shadow:0 0 0 3px rgba(20,184,166,.08)}
.codebar{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:10px 0 4px;flex-wrap:wrap}
.codestate{color:var(--dim);font-size:11.5px}
.codehint{color:var(--muted);font-size:11.5px;line-height:1.7;margin:2px 0 8px}
.hintbox{background:#0b1729;border:1px solid #223a5a;border-left:3px solid var(--amber);
  border-radius:10px;padding:13px 15px;font-size:13.5px;line-height:1.85;color:#f4e3bd}
.tabs{display:flex;gap:6px;margin-bottom:12px;flex-wrap:wrap}
.tab{border:1px solid var(--line);background:#0c1626;color:var(--muted);border-radius:8px;padding:6px 12px;font-size:12px}
.tab.on{border-color:rgba(45,212,191,.5);color:#99f6e4;background:rgba(45,212,191,.08)}
.hero{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.hero .lv{background:linear-gradient(180deg,rgba(45,212,191,.22),rgba(45,212,191,.08));
  border:1px solid rgba(45,212,191,.45);color:#99f6e4;border-radius:99px;padding:4px 13px;font-size:12px;font-weight:700}
.hero .xpbar{width:110px;height:7px;background:#0a1526;border:1px solid #1a2a45;border-radius:99px;overflow:hidden}
.hero .xpbar i{display:block;height:100%;background:linear-gradient(90deg,#14b8a6,#2dd4bf)}
.badgegrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.badge{background:#0c1626;border:1px solid var(--line);border-radius:12px;padding:13px 10px;text-align:center}
.badge .ico{font-size:25px;line-height:1}
.badge b{display:block;font-size:13px;margin-top:7px}
.badge span{display:block;color:var(--dim);font-size:11px;margin-top:3px;line-height:1.5}
.badge.off{opacity:.38;filter:grayscale(.7)}
.badge.on{border-color:rgba(45,212,191,.4);background:linear-gradient(180deg,rgba(45,212,191,.10),#0c1626)}
.topicgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.topiccard{background:#0c1626;border:1px solid var(--line);border-radius:12px;padding:12px 14px;cursor:pointer}
.topiccard:hover{border-color:#2d4a6b}
.topiccard .thead{display:flex;justify-content:space-between;align-items:center;gap:8px}
.topiccard b{font-size:14px}
.topicproblems{display:none;margin-top:10px;border-top:1px dashed #1b2a43;padding-top:8px}
.topiccard.open .topicproblems{display:block}
.tprobs{display:flex;flex-direction:column;gap:5px}
.tprob{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 8px;border-radius:8px;background:#0a1424;font-size:12.5px}
.tprob .tt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tprob .tbtn{display:flex;gap:5px;flex:none}
.tprob .mini{background:#16233a;border:1px solid var(--line);color:#c9d8ec;border-radius:6px;padding:3px 8px;font-size:11px}
.tprob .mini:hover{border-color:#33506f}
.tprob.done .tt{color:var(--dim);text-decoration:line-through}
.examconfig{padding:4vh 16px;flex:1;overflow:auto}
.exambody{flex:1;display:grid;grid-template-columns:1.1fr 1fr;gap:14px;padding:14px 16px;min-height:0}
.examleft{display:flex;flex-direction:column;min-height:0;gap:10px}
.examtabbar{display:flex;gap:6px;flex-wrap:wrap}
.examtab{border:1px solid var(--line);background:#0c1626;color:var(--muted);border-radius:8px;padding:6px 12px;font-size:12px}
.examtab.on{border-color:rgba(45,212,191,.5);color:#99f6e4;background:rgba(45,212,191,.08)}
.examstmt{flex:1;overflow:auto;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.examright{display:flex;flex-direction:column;min-height:0;background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.examactions{display:flex;gap:10px;align-items:center;padding:9px 13px;border-top:1px solid var(--line)}
@media (max-width:920px){.exambody{grid-template-columns:1fr;overflow:auto}.examstmt{max-height:40vh}}
.toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(10px);
  background:#13223a;border:1px solid #2b4668;color:#e6f0ff;padding:10px 16px;border-radius:10px;
  font-size:12.5px;opacity:0;pointer-events:none;transition:.2s;z-index:99;max-width:80vw}
.toast.show{opacity:1;transform:translateX(-50%)}
.spin{display:inline-block;width:12px;height:12px;border:2px solid rgba(255,255,255,.25);
  border-top-color:#fff;border-radius:50%;animation:sp .7s linear infinite;vertical-align:-2px;margin-right:6px}
@keyframes sp{to{transform:rotate(360deg)}}
/* scrollbars */
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-track{background:#0a1424}
::-webkit-scrollbar-thumb{background:#1e3350;border-radius:99px;border:2px solid #0a1424}
::-webkit-scrollbar-thumb:hover{background:#2c4a70}
::-webkit-scrollbar-corner{background:#0a1424}
/* coding workspace */
.ws{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;
  background:
    radial-gradient(1000px 520px at 8% -12%, rgba(45,212,191,.09), transparent 60%),
    radial-gradient(820px 460px at 102% -4%, rgba(96,165,250,.08), transparent 55%),
    var(--bg)}
.wshead{display:flex;align-items:center;gap:14px;padding:10px 16px;flex-wrap:wrap;
  border-bottom:1px solid var(--line);background:rgba(13,23,40,.92)}
.wsleft{display:flex;align-items:center;gap:11px;min-width:0}
.wsclose{background:#16233a;border:1px solid var(--line);color:var(--muted);border-radius:9px;
  width:32px;height:32px;font-size:15px;line-height:1;flex:none}
.wsclose:hover{color:var(--text);border-color:#2d435f}
.wstitle{display:flex;align-items:center;gap:9px;min-width:0}
.wstitle b{font-size:14.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:34vw}
.wsmini{padding:4px 9px;font-size:11px}
.wsmodes{display:flex;border:1px solid #24405e;border-radius:10px;overflow:hidden;flex:none}
.wsmodes button{background:#0c1626;border:0;color:var(--muted);padding:8px 16px;font-size:12.5px;transition:.15s}
.wsmodes button + button{border-left:1px solid #24405e}
.wsmodes button.on{background:linear-gradient(180deg,rgba(45,212,191,.24),rgba(45,212,191,.09));
  color:#99f6e4;font-weight:700;text-shadow:0 0 12px rgba(45,212,191,.35)}
.wsright{display:flex;align-items:center;gap:8px;margin-left:auto;flex-wrap:wrap}
.wsright kbd{background:#0a1526;border:1px solid #223553;border-radius:4px;padding:0 4px;
  font-size:10px;margin-left:5px;font-family:inherit;color:var(--dim)}
.pcchip{display:inline-flex;align-items:center;gap:7px;font-size:11.5px;color:var(--muted);
  border:1px solid var(--line);border-radius:99px;padding:5px 12px;background:#0c1626;cursor:default;white-space:nowrap}
.pcchip i{width:7px;height:7px;border-radius:99px;background:#3f5878;flex:none}
.pcchip.ok{color:#bbf7d0;border-color:rgba(74,222,128,.3)}
.pcchip.ok i{background:var(--green);box-shadow:0 0 8px rgba(74,222,128,.65)}
.pcchip.err{color:#fecaca;border-color:rgba(248,113,113,.45);cursor:pointer}
.pcchip.err i{background:var(--red);box-shadow:0 0 8px rgba(248,113,113,.6)}
.pcchip.busy i{background:var(--amber);animation:pcp 1s ease infinite}
@keyframes pcp{50%{opacity:.35}}
.wsbody{flex:1;display:grid;grid-template-columns:1.25fr 1fr;gap:14px;padding:14px 16px;min-height:0}
.wspanel{background:linear-gradient(180deg,rgba(19,31,50,.94),rgba(13,22,38,.94));
  border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);
  display:flex;flex-direction:column;min-height:0;overflow:hidden}
.edtop{display:flex;justify-content:space-between;gap:10px;padding:8px 13px;
  border-bottom:1px solid var(--line);font-size:11px;color:var(--dim);flex-wrap:wrap}
.edtop span:first-child{font-family:Consolas,"Cascadia Mono",monospace;color:#7f95b3}
.edwrap{flex:1;display:flex;min-height:0;background:#081120}
.gutter{width:52px;flex:none;background:#0a1424;border-right:1px solid #16233c;user-select:none}
.gutter > div{height:100%;overflow:hidden;padding:12px 0;color:#41597c;
  font-family:Consolas,"Cascadia Mono",monospace;font-size:12px;line-height:21px;text-align:right}
.gutter div div{height:21px;padding-right:10px}
.gutter div div.err{color:#fca5a5;background:rgba(248,113,113,.14);font-weight:700}
.edmain{position:relative;flex:1;min-width:0}
.edhl,.edmain textarea{position:absolute;inset:0;margin:0;border:0;padding:12px 14px;
  font-family:Consolas,"Cascadia Mono",monospace;font-size:13px;line-height:21px;
  tab-size:4;white-space:pre;overflow:auto}
.edhl{pointer-events:none;color:#d6e6f8;overflow:hidden;z-index:1}
.edmain textarea{background:transparent;color:transparent;caret-color:#5eead4;resize:none;
  outline:none;z-index:2;overflow:auto}
.edmain textarea::selection{background:rgba(45,212,191,.28)}
.tk-c{color:#54708f;font-style:italic}
.tk-s{color:#86efac}
.tk-k{color:#c4b5fd}
.tk-b{color:#fca5a5}
.tk-u{color:#7dd3fc}
.tk-d{color:#f5b64a}
.tk-n{color:#f5b64a}
.tk-f{color:#5eead4}
.edstatus{display:flex;justify-content:space-between;gap:10px;padding:6px 13px;
  border-top:1px solid var(--line);font-size:11px;color:var(--dim);font-variant-numeric:tabular-nums}
.respanel{padding:14px 15px}
.reshead2{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}
.reshead2 h3{margin:0;font-size:13.5px;letter-spacing:1px}
.metrics{display:flex;gap:15px;align-items:center;padding:11px 13px;margin-bottom:11px;
  background:#0c1626;border:1px solid var(--line);border-radius:12px}
.ringbox{flex:none}
.mgrid{flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.mcell{background:#0a1424;border:1px solid #1a2a45;border-radius:9px;padding:7px 9px;text-align:center}
.mcell b{display:block;font-size:16px;font-variant-numeric:tabular-nums}
.mcell span{color:var(--dim);font-size:10px}
.mcell.ok b{color:var(--green)} .mcell.warn b{color:var(--amber)} .mcell.bad b{color:var(--red)}
.mcell.wide{grid-column:1/-1;display:flex;align-items:baseline;justify-content:center;gap:8px;flex-wrap:wrap;row-gap:2px}
.mcell.wide b{font-size:13px;color:#c3d3e8}
.caselist{flex:1;overflow:auto;min-height:0;padding-right:3px}
.caseintro{color:var(--muted);font-size:12px;line-height:1.7;margin:2px 0 10px;
  background:rgba(96,165,250,.06);border:1px solid rgba(96,165,250,.22);border-radius:10px;padding:9px 12px}
.caseintro b{color:#bfdbfe}
.case{border:1px solid var(--line);border-radius:10px;margin:8px 0;background:#0c1626;overflow:hidden}
.case.good{border-color:rgba(74,222,128,.26)}
.case.bad{border-color:rgba(248,113,113,.34)}
.casehead{display:flex;justify-content:space-between;align-items:center;gap:10px;
  padding:9px 12px;cursor:pointer;font-size:12px;user-select:none}
.casehead:hover{background:#101d33}
.casehead .pill{margin-left:7px}
.casems{color:var(--dim);font-size:11px;font-variant-numeric:tabular-nums}
.casebody{display:none;padding:2px 12px 12px}
.case.open .casebody{display:block}
.io{margin:7px 0}
.io label{display:block;font-size:10px;color:var(--dim);letter-spacing:1.5px;margin-bottom:4px}
.io pre{margin:0;background:#081120;border:1px solid #16233c;border-radius:8px;padding:8px 10px;
  font-family:Consolas,"Cascadia Mono",monospace;font-size:11.5px;line-height:1.55;color:#c9d8ec;
  max-height:170px;overflow:auto;white-space:pre-wrap;word-break:break-all}
.casedetail{margin:8px 0 0;background:rgba(248,113,113,.07);border:1px solid rgba(248,113,113,.28);
  border-radius:8px;padding:8px 10px;font-size:11.5px;line-height:1.65;color:#fecaca;
  white-space:pre-wrap;word-break:break-all;max-height:180px;overflow:auto}
.casenote{margin:8px 0 0;color:var(--amber);font-size:11px;line-height:1.6}
@media (max-width:920px){
  .wsbody{grid-template-columns:1fr;grid-template-rows:minmax(340px,52vh) minmax(320px,1fr);overflow:auto}
  .wshead{padding:8px 10px;gap:8px}
  .wstitle b{max-width:40vw;font-size:13.5px}
  .wsmini{padding:3px 8px;font-size:10.5px}
  .wsmodes button{padding:7px 12px;font-size:12px}
  .wsright{margin-left:0;gap:6px}
  .wsright kbd{display:none}
  .wsright .btn{padding:7px 10px;font-size:11.5px}
  .pcchip{padding:4px 10px;font-size:10.5px}
  .mgrid{grid-template-columns:repeat(2,1fr)}
  .metrics{gap:10px;padding:9px 10px}
}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div class="brand">HOT 100<span>训练台</span>
      <small>ACM / 核心代码 · Python · 25 分钟一题</small>
    </div>
    <div class="topright">
      <span class="chip" id="dateChip">--</span>
      <span class="chip dim" id="deadlineChip">截止 --</span>
      <button class="iconbtn" id="btnSettings">设置</button>
      <button class="iconbtn" id="btnReplan">重排今日</button>
    </div>
  </div>

  <div class="hero" style="margin-bottom:14px">
    <span class="lv" id="heroLv">Lv1</span>
    <div class="xpbar" title="等级经验"><i id="heroXpBar" style="width:0%"></i></div>
    <span class="chip" id="heroXp">0 XP</span>
    <span class="chip" id="heroStreak">🔥 0 天</span>
    <button class="iconbtn" id="btnBadges">🏅 徽章 <span id="heroBadgeCount">0</span></button>
  </div>

  <div class="tabs" id="navTabs">
    <button class="tab on" data-view="practice">练习计划</button>
    <button class="tab" data-view="topic">专题练习</button>
    <button class="tab" data-view="exam">模拟考试</button>
    <button class="tab" data-view="interview">手撕面试</button>
    <button class="tab" data-view="report">复盘报告</button>
  </div>

  <div class="warn hidden" id="warnBox"></div>

  <div class="main" id="viewPractice">
    <section class="left">
      <div class="statgrid">
        <div class="stat"><b id="statDone">0</b><span>已完成 / 总题数</span></div>
        <div class="stat"><b id="statToday">0</b><span>今日完成</span></div>
        <div class="stat"><b id="statMinutes">0</b><span>今日分钟</span></div>
        <div class="stat"><b id="statLeft">0</b><span>剩余题数</span></div>
      </div>
      <div class="panel pad progressline">
        <div class="pbar"><i id="globalBar" style="width:0%"></i></div>
        <div class="pmeta"><span id="progressText">--</span><span id="paceText">--</span></div>
      </div>

      <div class="panel pad" style="margin-top:16px">
        <div class="sect-head">
          <h2>今日安排</h2>
          <span id="planMeta">--</span>
        </div>
        <div class="items" id="items"><div class="empty">正在加载…</div></div>
      </div>

      <div class="panel recent" style="margin-top:16px">
        <div class="sect-head"><h2>最近记录</h2><span>完成状态会决定复习间隔</span></div>
        <div id="recent"><div class="empty">还没有记录。</div></div>
      </div>
    </section>

    <aside class="right side">
      <div class="panel timer" id="timerCard">
        <div class="empty">正在加载…</div>
      </div>
      <div class="panel pad">
        <div class="sect-head"><h2>今日节奏</h2><span id="paceMeta">--</span></div>
        <div class="tip" id="rhythm">新题 25 分钟、复习 15 分钟。超时不算失败，先标记状态，明天会优先重排。</div>
        <div class="actions">
          <button class="btn primary" id="btnCodeQuick">写代码</button>
          <button class="btn ghost" id="btnStatementQuick">看题面</button>
          <button class="btn ghost" id="btnHintQuick">要提示</button>
          <button class="btn ghost" id="btnRefQuick">参考答案</button>
        </div>
      </div>
      <div class="panel pad">
        <div class="sect-head"><h2>状态说明</h2></div>
        <div class="tip">
          <b style="color:#bbf7d0">独立完成</b>：不看提示、不看题解。<br>
          <b style="color:#fde68a">借提示完成</b>：用过提示，1 天和 5 天后复习。<br>
          <b style="color:#bfdbfe">看题解后复现</b>：看过参考，1 天和 4 天后复习。<br>
          <b style="color:#fecaca">未完成</b>：明天优先重新安排。
        </div>
      </div>
    </aside>
  </div>

  <div class="panel pad hidden" id="viewTopic" style="margin-top:16px">
    <div class="sect-head">
      <h2>专题练习</h2>
      <div class="tabs" style="margin:0">
        <button class="tab on" id="topicGroupBtn">按分组</button>
        <button class="tab" id="topicOfficialBtn">按标签</button>
      </div>
    </div>
    <div class="tip" style="margin:8px 0 12px">挑一个专题集中练：可以「加练」进今天计划（25 分钟/题），也可以直接「写代码」自由练习（全过 +10 XP）。</div>
    <div id="topicList"><div class="empty">正在加载专题…</div></div>
  </div>

  <div class="hidden" id="viewReport" style="margin-top:16px">
    <div class="panel pad">
      <div class="sect-head"><h2>最近 7 天</h2><span id="weekMeta">--</span></div>
      <div id="weekChart"><div class="empty">正在加载…</div></div>
    </div>
    <div class="panel pad" style="margin-top:16px">
      <div class="sect-head"><h2>失败指纹（近 14 天）</h2><span>规则归因 + 教练归因，驱动迁移排题</span></div>
      <div id="fingerBox"><div class="empty">暂无失败记录。</div></div>
    </div>
    <div class="panel pad" style="margin-top:16px">
      <div class="sect-head"><h2>复盘档案</h2><span>教练点评 / 考试 / 面试</span></div>
      <div id="reportList"><div class="empty">正在加载…</div></div>
    </div>
  </div>

  <footer>本地运行 · 数据保存在 data/state.db · 关闭页面不会丢失进度</footer>
</div>

<div class="overlay hidden" id="overlay">
  <div class="modal">
    <div class="mhead"><h3 id="modalTitle"></h3><button class="mclose" id="modalClose">×</button></div>
    <div class="mbody" id="modalBody"></div>
  </div>
</div>

<div class="ws hidden" id="ws">
  <div class="wshead">
    <div class="wsleft">
      <button class="wsclose" id="wsBack" title="返回仪表盘（Esc）">←</button>
      <div class="wstitle">
        <b id="wsTitle">#--</b>
        <span class="pill muted" id="wsDiff">--</span>
        <button class="btn ghost wsmini" id="wsStatement">题面</button>
      </div>
    </div>
    <div class="wsmodes" id="wsModes">
      <button data-mode="acm" class="on">ACM 模式</button>
      <button data-mode="core">核心代码模式</button>
    </div>
    <div class="wsright">
      <span class="pcchip" id="wsPc" title="后台自动预编译，无需手动操作"><i></i>预编译待命</span>
      <button class="btn ghost" id="wsReset">重置模板</button>
      <button class="btn" id="wsSave">保存<kbd>Ctrl+S</kbd></button>
      <button class="btn primary" id="wsRun">运行全部用例<kbd>Ctrl+↵</kbd></button>
    </div>
  </div>
  <div class="wsbody">
    <div class="wspanel">
      <div class="edtop"><span id="wsFile">--</span><span id="wsModeDoc">--</span></div>
      <div class="edwrap">
        <div class="gutter"><div id="wsGutter"></div></div>
        <div class="edmain">
          <pre class="edhl" id="wsHl" aria-hidden="true"></pre>
          <textarea id="wsArea" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off"></textarea>
        </div>
      </div>
      <div class="edstatus"><span id="wsPos">行 1，列 1</span><span id="wsSaveState">就绪</span></div>
    </div>
    <div class="wspanel respanel">
      <div class="tabs" id="wsRightTabs" style="margin:0 0 10px">
        <button class="tab on" data-rt="cases">用例结果</button>
        <button class="tab" data-rt="coach">教练点评</button>
        <span class="pill muted" id="wsBest" style="margin-left:auto;align-self:center">尚未运行</span>
      </div>
      <div id="wsCasesPane" style="display:flex;flex-direction:column;flex:1;min-height:0">
        <div class="metrics hidden" id="wsMetrics"></div>
        <div class="caselist" id="wsCases"><div class="empty">正在加载…</div></div>
      </div>
      <div id="wsCoachPane" class="hidden" style="flex:1;overflow:auto;min-height:0">
        <div class="caseintro">教练会先跑一遍官方用例，再基于<b>真实运行数据</b>点评代码质量、思路与训练方法。
          <span id="wsCoachProvider" style="color:var(--dim)"></span></div>
        <button class="btn primary" id="wsCoachBtn">让教练看看这份代码</button>
        <span class="codestate" id="wsCoachState" style="margin-left:10px"></span>
        <div class="md" id="wsCoachOut" style="margin-top:12px"></div>
        <div id="wsCoachAdj"></div>
      </div>
    </div>
  </div>
</div>

<div class="ws hidden" id="examShell">
  <div class="wshead">
    <div class="wsleft">
      <button class="wsclose" id="examBack">←</button>
      <div class="wstitle"><b>模拟考试</b><span class="pill info" id="examSourcePill">精选池</span></div>
    </div>
    <div class="wsright">
      <span class="chip" id="examClock">--:--</span>
      <button class="btn primary" id="examSubmit">交卷</button>
    </div>
  </div>
  <div class="examconfig" id="examConfig">
    <div class="panel pad" style="max-width:520px;margin:6vh auto">
      <div class="sect-head"><h2>配置本场考试</h2></div>
      <div class="grid2">
        <div class="field"><label>中等题</label><input type="number" id="examMedium" min="1" max="3" value="2"></div>
        <div class="field"><label>困难题</label><input type="number" id="examHard" min="0" max="2" value="1"></div>
      </div>
      <div class="field"><label>时长（分钟）</label><input type="number" id="examMinutes" min="30" max="120" value="60"></div>
      <div class="field"><label>题源</label>
        <select id="examSource"><option value="pool">精选池（离线，332 题）</option><option value="online">全题库在线随机（需联网）</option></select>
      </div>
      <div class="tip">考试只展示输入样例，不下发期望输出；运行只告诉你「过/没过与第几个用例」，不落盘、不影响练习数据。</div>
      <div class="mfoot"><button class="btn primary" id="examStartBtn">开始考试</button></div>
    </div>
  </div>
  <div class="exambody hidden" id="examBody">
    <div class="examleft">
      <div class="examtabbar" id="examTabs"></div>
      <div class="examstmt" id="examStmt"></div>
    </div>
    <div class="examright">
      <div class="edtop"><span id="examTitle">--</span><span>核心代码模式</span></div>
      <div class="edwrap" style="flex:1;min-height:0">
        <textarea class="editor" id="examArea" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off"
          style="height:100%;min-height:240px"></textarea>
      </div>
      <div class="examactions">
        <button class="btn" id="examRun">运行</button>
        <span class="codestate" id="examRes">未运行</span>
      </div>
    </div>
  </div>
</div>

<div class="ws hidden" id="interviewShell">
  <div class="wshead">
    <div class="wsleft">
      <button class="wsclose" id="interviewBack">←</button>
      <div class="wstitle"><b>手撕面试</b><span class="pill warn">严格模式</span></div>
    </div>
    <div class="wsright">
      <span class="chip" id="interviewClock">--:--</span>
      <button class="btn primary" id="interviewSubmit">提交并结束</button>
    </div>
  </div>
  <div class="examconfig" id="interviewConfig">
    <div class="panel pad" style="max-width:520px;margin:6vh auto">
      <div class="sect-head"><h2>面试设置</h2></div>
      <div class="field"><label>时长（分钟）</label><input type="number" id="interviewMinutes" min="15" max="90" value="35"></div>
      <div class="field"><label>难度</label>
        <select id="interviewDiff"><option value="mixed">混合</option><option value="easy">简单</option><option value="medium">中等</option><option value="hard">困难</option></select>
      </div>
      <div class="tip">锁定核心代码模式，隐藏提示/参考/重置；先口述思路，再限时手撕。</div>
      <div class="mfoot"><button class="btn primary" id="interviewStartBtn">开始面试</button></div>
    </div>
  </div>
  <div class="examconfig hidden" id="interviewOutline">
    <div class="panel pad" style="max-width:760px;margin:4vh auto">
      <div class="sect-head"><h2>口述思路（限时 3 分钟）</h2></div>
      <div class="field"><label>思路 / 数据结构 / 时间复杂度 / 边界条件</label>
        <textarea id="outlineText" rows="8" placeholder="例：用哈希表记录前缀和…… 时间 O(n)，空间 O(n)…… 边界：空数组、全 0……"></textarea></div>
      <div class="mfoot"><button class="btn primary" id="outlineSubmit">提交思路，开始手撕</button></div>
    </div>
  </div>
  <div class="exambody hidden" id="interviewBody">
    <div class="examleft"><div class="examstmt" id="interviewStmt"></div></div>
    <div class="examright">
      <div class="edtop"><span id="interviewTitle">--</span><span>核心代码模式（锁定）</span></div>
      <div class="edwrap" style="flex:1;min-height:0">
        <textarea class="editor" id="interviewArea" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off"
          style="height:100%;min-height:240px"></textarea>
      </div>
      <div class="examactions"><button class="btn" id="interviewRun">运行</button><span class="codestate" id="interviewRes">未运行</span></div>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v == null ? "" : v).replace(/[&<>"']/g, (c) => (
  {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]
));
const STATUS = {
  pending:["未开始","muted"], doing:["进行中","live"], done:["已完成","ok"],
  unfinished:["未完成","bad"], expired:["已过期","muted"]
};
const RESULT = {
  done:["独立完成","ok"], hinted:["借提示完成","warn"],
  rewritten:["看题解后复现","info"], unfinished:["未完成","bad"]
};
let state = null, selectedId = null, busy = false, lastRefresh = 0;

function toast(msg){
  const el = $("#toast"); el.textContent = msg; el.classList.add("show");
  clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("show"), 2600);
}
async function api(path, body){
  const opt = body === undefined ? {} : {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)
  };
  const res = await fetch(path, opt);
  const data = await res.json().catch(() => ({ok:false, error:"响应不是 JSON"}));
  if(!res.ok || data.ok === false) throw new Error(data.error || ("HTTP " + res.status));
  return data;
}
function fmtClock(sec){
  sec = Math.max(0, Math.floor(sec));
  const m = String(Math.floor(sec/60)).padStart(2,"0");
  const s = String(sec%60).padStart(2,"0");
  return m + ":" + s;
}
function minutes(sec){ return Math.max(0, Math.round(sec/60)); }
function parseDT(s){ return s ? new Date(s.replace(" ","T")) : null; }
function activeItem(){
  if(!state) return null;
  return state.items.find(i => i.id === state.current_item_id) || null;
}
function currentItem(){
  if(!state) return null;
  return state.items.find(i => i.id === selectedId) || activeItem() || state.items.find(i => i.status !== "done") || state.items[0] || null;
}
function itemResult(i){
  const s = i.session || {};
  return s.result || (i.status === "done" ? "done" : null);
}

function render(){
  if(!state) return;
  const p = state.progress || {};
  const total = p.total || 0, done = p.done || 0;
  $("#dateChip").textContent = state.day_week;
  $("#deadlineChip").textContent = "截止 " + state.deadline;
  $("#statDone").textContent = done + " / " + total;
  $("#statToday").textContent = p.sessions_today || 0;
  $("#statMinutes").textContent = p.minutes_today || 0;
  $("#statLeft").textContent = p.remaining || 0;
  const pct = total ? Math.round(done * 100 / total) : 0;
  $("#globalBar").style.width = pct + "%";
  $("#progressText").textContent = "总进度 " + pct + "% · 还剩 " + (p.remaining || 0) + " 题";
  $("#paceText").textContent = "距截止 " + state.days_left + " 天 · 今日目标 " + state.target_new + " 道新题";
  $("#planMeta").textContent = "新题 " + state.items.filter(i=>i.kind==="new").length +
    " · 复习 " + state.items.filter(i=>i.kind==="review").length +
    " · 预计 " + state.planned_minutes + " 分钟";
  $("#paceMeta").textContent = state.session_start + "–" + state.session_end;
  renderHero();

  const warn = $("#warnBox");
  if(state.warnings && state.warnings.length){
    warn.classList.remove("hidden");
    warn.innerHTML = state.warnings.map(w => "⚠ " + esc(w)).join("<br>");
  } else { warn.classList.add("hidden"); }

  if(!selectedId && state.items.length){
    selectedId = (activeItem() || state.items.find(i => i.status !== "done") || state.items[0] || {}).id || null;
  }
  renderItems();
  renderTimer();
  renderRecent();
}

function renderHero(){
  const m = (state && state.motivation) || {};
  $("#heroLv").textContent = "Lv" + (m.level || 1);
  const need = m.level_need || 1;
  $("#heroXpBar").style.width = Math.min(100, Math.round((m.level_xp || 0) * 100 / need)) + "%";
  $("#heroXp").textContent = (m.xp || 0) + " XP · " + (m.level_xp || 0) + "/" + need;
  $("#heroStreak").textContent = "🔥 " + (m.streak || 0) + " 天";
  $("#heroBadgeCount").textContent = m.badge_count || 0;
}
const BADGE_ICONS = {
  first_ac:"🗡️", streak7:"🔥", streak30:"🌕", hard_first:"🦴", exam_pass:"📝",
  exam_full:"💯", interview_debut:"🎤", interview_full:"🏆", topic_master:"🧭",
  night_owl:"🦉", century:"⚒️", conqueror:"👑"
};
async function openBadges(){
  try{
    const d = await api("/api/badges");
    const html = '<div class="badgegrid">' + d.badges.map(b =>
      '<div class="badge ' + (b.unlocked ? "on" : "off") + '">' +
      '<div class="ico">' + (BADGE_ICONS[b.id] || "🏅") + '</div>' +
      '<b>' + esc(b.name) + '</b><span>' + esc(b.desc) + '</span>' +
      '<div class="pill ' + (b.unlocked ? "ok" : "muted") + '" style="margin-top:7px">' +
      (b.unlocked ? "已解锁" : "未解锁") + '</div></div>').join("") + '</div>';
    openModal("徽章墙", html, true);
  }catch(e){ toast(e.message); }
}
$("#btnBadges").addEventListener("click", openBadges);

/* ---------------- 导航与专题（P2） ---------------- */
let activeView = "practice", topicTag = "group", topicData = null;
function switchView(view){
  const btn = document.querySelector('#navTabs [data-view="' + view + '"]');
  if(btn && btn.dataset.locked){ toast("该功能将在后续阶段开放"); return; }
  if(view === "exam"){ openExam(); return; }
  if(view === "interview"){ openInterview(); return; }
  activeView = view;
  document.querySelectorAll("#navTabs .tab").forEach(t => t.classList.toggle("on", t.dataset.view === view));
  $("#viewPractice").classList.toggle("hidden", view !== "practice");
  $("#viewTopic").classList.toggle("hidden", view !== "topic");
  $("#viewReport").classList.toggle("hidden", view !== "report");
  if(view === "topic") loadTopics();
  if(view === "report") loadReports();
}
document.querySelectorAll("#navTabs .tab").forEach(t =>
  t.addEventListener("click", () => switchView(t.dataset.view)));
$("#topicGroupBtn").addEventListener("click", () => { topicTag = "group"; loadTopics(); });
$("#topicOfficialBtn").addEventListener("click", () => { topicTag = "official"; loadTopics(); });

async function loadTopics(){
  $("#topicList").innerHTML = '<div class="empty"><span class="spin"></span>正在加载专题…</div>';
  try{
    const d = await api("/api/topics?tag=" + topicTag);
    topicData = d;
    renderTopics();
  }catch(e){ $("#topicList").innerHTML = '<div class="empty">加载失败：' + esc(e.message) + '</div>'; }
}
function renderTopics(){
  const list = (topicData && topicData.topics) || [];
  if(!list.length){ $("#topicList").innerHTML = '<div class="empty">没有专题。</div>'; return; }
  $("#topicList").innerHTML = '<div class="topicgrid">' + list.map((t, idx) =>
    '<div class="topiccard" data-i="' + idx + '">' +
    '<div class="thead"><b>' + esc(t.name) + '</b>' +
    '<span class="pill ' + (t.done === t.count ? 'ok' : 'muted') + '">' + t.done + '/' + t.count + '</span></div>' +
    '<div class="topicproblems"><div class="tprobs">' + t.problems.map(p =>
      '<div class="tprob' + (p.status === "done" ? ' done' : '') + '">' +
      '<span class="tt">#' + p.id + ' ' + esc(p.title) + ' · ' + esc(p.difficulty) + '</span>' +
      '<span class="tbtn">' +
      '<button class="mini" data-add="' + p.id + '">加练</button>' +
      '<button class="mini" data-code="' + p.id + '">写代码</button>' +
      '</span></div>').join("") + '</div></div></div>').join("") + '</div>';
  $("#topicList").querySelectorAll(".topiccard").forEach(card => {
    card.addEventListener("click", (e) => {
      if(e.target.dataset.add || e.target.dataset.code) return;
      card.classList.toggle("open");
    });
  });
  $("#topicList").querySelectorAll("[data-add]").forEach(b =>
    b.addEventListener("click", () => addExtra(Number(b.dataset.add))));
  $("#topicList").querySelectorAll("[data-code]").forEach(b =>
    b.addEventListener("click", () => openTopicPractice(Number(b.dataset.code))));
}
async function addExtra(pid){
  try{
    await api("/api/plan/add", {problem_id: pid});
    toast("已加入今天计划（25 分钟/题）");
    await refresh(true);
    switchView("practice");
  }catch(e){ toast(e.message); }
}
function openTopicPractice(pid){
  const p = (topicData.topics || []).flatMap(t => t.problems).find(x => x.id === pid);
  if(!p){ toast("找不到题目"); return; }
  openWorkspace({problem_id: p.id, title: p.title, difficulty: p.difficulty, free: true});
}

/* ---------------- 教练与复盘报告（P5） ---------------- */
const FINGER_LABEL = {boundary:"边界遗漏", complexity:"复杂度超标", api_misuse:"节点/接口误用",
  format:"输出格式", wrong_answer:"思路偏差", pattern_miss:"模式识别"};
const ADJ_LABEL = {focus_tags:"重点专题", daily_target:"每日目标题数", deadline:"截止日期",
  exam_cadence:"考试频率", max_new_per_day:"每日新题上限"};
const KIND_LABEL = {review:"代码点评", exam:"考试复盘", interview:"面试复盘",
  followups:"面试追问", followup_score:"追问评分"};
let coachCfg = null;

async function ensureCoachConsent(){
  try{ coachCfg = await api("/api/coach/config"); }catch(e){ toast(e.message); return false; }
  if(coachCfg.provider === "local" || coachCfg.consent) return true;
  return await new Promise(resolve => {
    const html = '<div class="gate"><b>教练隐私说明</b><br>' +
      '点击点评/复盘时，你的<b>代码、题面与运行结果</b>会发送到你配置的模型服务' +
      '（当前：' + esc(coachCfg.base_url) + ' · ' + esc(coachCfg.model) + '）。<br>' +
      'API key 只保存在本机 data/secrets.json，接口只回掩码；本地规则版不发送任何数据。</div>' +
      '<label class="check"><input type="checkbox" id="consentChk">我已了解并同意</label>' +
      '<div class="mfoot"><button class="btn" id="consentNo">取消</button>' +
      '<button class="btn primary" id="consentYes" disabled>同意并继续</button></div>';
    openModal("教练隐私说明", html);
    $("#consentChk").onchange = e => { $("#consentYes").disabled = !e.target.checked; };
    $("#consentNo").onclick = () => { closeModal(); resolve(false); };
    $("#consentYes").onclick = async () => {
      try{ coachCfg = await api("/api/coach/config", {consent:true}); closeModal(); resolve(true); }
      catch(e){ toast(e.message); resolve(false); }
    };
  });
}

function renderCoachAdj(adj, box){
  if(!adj || !Object.keys(adj).length){ box.innerHTML = ""; return; }
  box.innerHTML = '<div class="caseintro" style="margin-top:12px"><b>教练建议调整训练计划</b>（勾选确认后才会生效）：</div>' +
    Object.keys(adj).map(k =>
      '<label class="check"><input type="checkbox" class="adjChk" data-k="' + esc(k) + '" checked>' +
      esc(ADJ_LABEL[k] || k) + '：<b>' + esc(JSON.stringify(adj[k])) + '</b></label>').join("") +
    '<div class="mfoot"><button class="btn primary adjApply">应用所选调整</button></div>';
  box.querySelector(".adjApply").onclick = async () => {
    const fields = {};
    box.querySelectorAll(".adjChk:checked").forEach(c => { fields[c.dataset.k] = adj[c.dataset.k]; });
    if(!Object.keys(fields).length){ toast("没有勾选任何调整"); return; }
    try{
      const r = await api("/api/coach/apply", {fields});
      toast("已应用：" + Object.keys(r.applied).map(k => ADJ_LABEL[k] || k).join("、"));
      if(r.note) toast(r.note);
      box.innerHTML = '<div class="donebox">已应用所选调整。</div>';
      refresh(true);
    }catch(e){ toast(e.message); }
  };
}

async function coachReport(kind, id, title){
  try{
    toast("正在生成复盘报告…");
    const d = await api("/api/coach/report", {kind, id});
    openModal(title, '<div class="md">' + d.content_html + '</div><div id="reportAdj"></div>', true);
    renderCoachAdj(d.adjustments, $("#reportAdj"));
    if(d.note) toast(d.note);
  }catch(e){ toast(e.message); }
}

async function loadReports(){
  $("#reportList").innerHTML = '<div class="empty"><span class="spin"></span>正在加载…</div>';
  try{
    const d = await api("/api/reports");
    renderWeek(d.week || {});
    renderFingers(d.fingers || [], d.tag_labels || {});
    renderReportList(d);
  }catch(e){ $("#reportList").innerHTML = '<div class="empty">加载失败：' + esc(e.message) + '</div>'; }
}
function renderWeek(week){
  const days = [];
  for(let i=6;i>=0;i--){
    const dt = new Date(Date.now() - i*86400000);
    const key = dt.getFullYear() + "-" + String(dt.getMonth()+1).padStart(2,"0") + "-" + String(dt.getDate()).padStart(2,"0");
    days.push({key, label: key.slice(5), ...(week[key] || {done:0, minutes:0})});
  }
  const max = Math.max(30, ...days.map(x => x.minutes));
  const W = 560, H = 150, bw = 46, gap = (W - 7*bw) / 8;
  let svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" style="width:100%;max-width:640px">';
  days.forEach((x, i) => {
    const h = Math.round(x.minutes / max * 96);
    const px = gap + i*(bw+gap), py = 112 - h;
    svg += '<rect x="' + px + '" y="' + py + '" width="' + bw + '" height="' + h + '" rx="5" fill="' +
      (x.minutes ? "#14b8a6" : "#152540") + '"/>' +
      '<text x="' + (px+bw/2) + '" y="' + (py-6) + '" text-anchor="middle" fill="#8ea3c0" font-size="10">' +
      (x.minutes ? x.minutes + "m" : "") + '</text>' +
      '<text x="' + (px+bw/2) + '" y="128" text-anchor="middle" fill="#61748f" font-size="10">' + x.label + '</text>' +
      '<text x="' + (px+bw/2) + '" y="142" text-anchor="middle" fill="#4f637e" font-size="9">' +
      (x.done ? x.done + " 项" : "") + '</text>';
  });
  svg += '</svg>';
  $("#weekChart").innerHTML = svg;
  const total = days.reduce((s,x) => s + x.minutes, 0);
  $("#weekMeta").textContent = "合计 " + total + " 分钟 · " + days.reduce((s,x) => s + x.done, 0) + " 项完成";
}
function renderFingers(fingers, labels){
  const box = $("#fingerBox");
  if(!fingers.length){ box.innerHTML = '<div class="empty">暂无失败记录。失败运行会自动归因到这里。</div>'; return; }
  const max = Math.max(...fingers.map(f => f.n));
  box.innerHTML = fingers.map(f =>
    '<div style="display:flex;align-items:center;gap:10px;margin:7px 0">' +
    '<span style="width:130px;font-size:12.5px">' + esc(labels[f.tag] || FINGER_LABEL[f.tag] || f.tag) + '</span>' +
    '<div class="pbar" style="flex:1"><i style="width:' + Math.round(f.n*100/max) + '%"></i></div>' +
    '<span class="pill muted">' + f.n + '</span></div>').join("");
}
function renderReportList(d){
  const box = $("#reportList");
  let html = "";
  (d.reviews || []).forEach(r => {
    html += '<div class="rrow" data-review="' + r.id + '" style="cursor:pointer"><div>' +
      '<span class="t">' + esc(KIND_LABEL[r.kind] || r.kind) + '</span> ' +
      '<span class="m">' + esc(r.ref_key) + '</span></div>' +
      '<div class="m"><span class="pill ' + (r.provider === "local" ? "muted" : "info") + '">' +
      esc(r.provider) + '</span> ' + esc((r.created_at || "").slice(5, 16)) + '</div></div>';
  });
  (d.exams || []).forEach(e => {
    html += '<div class="rrow" data-exam="' + e.id + '" style="cursor:pointer"><div>' +
      '<span class="t">考试 #' + e.id + '</span> <span class="m">得分 ' + (e.score == null ? "—" : e.score) +
      ' · ' + (e.passed || 0) + '/' + (e.total || 0) + '</span></div>' +
      '<div class="m">' + esc((e.created_at || "").slice(5, 16)) + (e.late ? ' · 超时' : '') + '</div></div>';
  });
  (d.interviews || []).forEach(v => {
    html += '<div class="rrow" data-iv="' + v.id + '" style="cursor:pointer"><div>' +
      '<span class="t">面试 #' + v.id + ' · 题 ' + v.problem_id + '</span> ' +
      '<span class="m">通过率 ' + (v.pass_rate == null ? "—" : v.pass_rate + "%") +
      ' · 印象分 ' + (v.impression == null ? "—" : v.impression) + '</span></div>' +
      '<div class="m">' + esc((v.created_at || "").slice(5, 16)) + '</div></div>';
  });
  box.innerHTML = html || '<div class="empty">还没有复盘档案。完成练习/考试/面试后，可请教练生成点评。</div>';
  box.querySelectorAll("[data-review]").forEach(el => el.addEventListener("click", () => {
    const r = (d.reviews || []).find(x => x.id === Number(el.dataset.review));
    if(!r) return;
    let body;
    if(r.kind === "followups"){
      try{ body = '<ul>' + JSON.parse(r.content).map(q => '<li>' + esc(q) + '</li>').join("") + '</ul>'; }
      catch(e){ body = '<pre class="code">' + esc(r.content) + '</pre>'; }
    }else if(r.kind === "followup_score"){
      body = '<pre class="code">' + esc(r.content) + '</pre>';
    }else{
      body = '<div class="md">' + r.content_html + '</div>';
    }
    openModal(KIND_LABEL[r.kind] || r.kind, body, true);
  }));
  box.querySelectorAll("[data-exam]").forEach(el => el.addEventListener("click", async () => {
    try{
      const e = await api("/api/exam?id=" + el.dataset.exam);
      let html = '<div class="donebox"><b>得分 ' + e.score + '</b> · ' + e.passed + '/' + e.total +
        ' · 用时 ' + minutes(e.elapsed_sec) + ' 分钟' + (e.late ? ' · 超时提交' : '') + '</div>';
      html += e.problems.map(p => '<div class="rrow"><div><span class="t">#' + p.problem_id + ' ' + esc(p.title) +
        '</span> <span class="m">' + esc(p.difficulty) + '</span></div><div class="m">' +
        (p.pass_rate == null ? "未作答" : p.pass_rate + "%") + '</div></div>').join("");
      html += '<div class="mfoot"><button class="btn primary" id="examReportCoach">生成教练复盘</button></div>';
      openModal("考试 #" + e.exam_id, html);
      $("#examReportCoach").onclick = () => coachReport("exam", e.exam_id, "考试复盘 #" + e.exam_id);
    }catch(err){ toast(err.message); }
  }));
  box.querySelectorAll("[data-iv]").forEach(el => el.addEventListener("click", async () => {
    try{
      const v = await api("/api/interview?id=" + el.dataset.iv);
      let html = '<div class="donebox"><b>通过率 ' + v.pass_rate + '%</b> · 运行 ' + v.runs +
        ' 次 · 首跑 ' + (v.first_run_sec == null ? "—" : v.first_run_sec + " 秒") +
        ' · 印象分 ' + v.impression + '</div>';
      if(v.outline_text) html += '<div class="caseintro"><b>口述思路：</b>' + esc(v.outline_text) + '</div>';
      html += '<pre class="code">' + esc(v.code || "（无代码）") + '</pre>';
      html += '<div class="mfoot"><button class="btn primary" id="ivReportCoach">生成教练复盘</button></div>';
      openModal("面试 #" + v.interview_id + " · " + esc(v.title), html, true);
      $("#ivReportCoach").onclick = () => coachReport("interview", v.interview_id, "面试复盘 #" + v.interview_id);
    }catch(err){ toast(err.message); }
  }));
}

/* ---------------- 模拟考试（P3） ---------------- */
const exam = {id:null, problems:[], cur:0, deadline:null, timer:null, codes:{}, running:false, submitting:false};
function openExam(){
  $("#examShell").classList.remove("hidden");
  document.body.style.overflow = "hidden";
  $("#examConfig").classList.remove("hidden");
  $("#examBody").classList.add("hidden");
}
function closeExam(){
  clearInterval(exam.timer);
  $("#examShell").classList.add("hidden");
  document.body.style.overflow = "";
}
$("#examBack").addEventListener("click", () => { if(confirm("退出考试？未提交的作答会丢失。")) closeExam(); });
$("#examStartBtn").addEventListener("click", startExam);
async function startExam(){
  try{
    const d = await api("/api/exam/start", {
      medium:Number($("#examMedium").value), hard:Number($("#examHard").value), minutes:Number($("#examMinutes").value),
      source:$("#examSource").value
    });
    exam.id = d.exam_id; exam.problems = d.problems; exam.cur = 0;
    exam.deadline = new Date(d.deadline.replace(" ","T")); exam.codes = {};
    $("#examSourcePill").textContent = $("#examSource").value === "online" ? "全题库在线" : "精选池";
    $("#examConfig").classList.add("hidden");
    $("#examBody").classList.remove("hidden");
    selectExamProblem(0);
    exam.timer = setInterval(tickExam, 1000);
    tickExam();
  }catch(e){ toast(e.message); }
}
function renderExamTabs(){
  $("#examTabs").innerHTML = exam.problems.map((p,i) =>
    '<button class="examtab' + (i===exam.cur?' on':'') + '" data-i="'+i+'">#'+p.id+' · '+esc(p.difficulty)+'</button>').join("");
  $("#examTabs").querySelectorAll(".examtab").forEach(t =>
    t.addEventListener("click", () => { saveExamDraft(); selectExamProblem(Number(t.dataset.i)); }));
}
function selectExamProblem(i){
  exam.cur = i;
  const p = exam.problems[i];
  $("#examTitle").textContent = "#" + p.id + " " + p.title;
  let html = '<div class="md">' + p.statement_html + '</div>';
  if(p.input_preview && p.input_preview.length){
    html += '<div class="caseintro">输入样例预览（不含输出）：' +
      p.input_preview.map(x => '<pre>' + esc(x) + '</pre>').join("") + '</div>';
  }
  $("#examStmt").innerHTML = html;
  $("#examArea").value = exam.codes[p.id] || "";
  $("#examRes").textContent = "未运行";
  renderExamTabs();
}
async function saveExamDraft(){
  const p = exam.problems[exam.cur];
  if(!p) return;
  exam.codes[p.id] = $("#examArea").value;
  try{ await api("/api/exam/save", {exam_id:exam.id, problem_id:p.id, code:exam.codes[p.id]}); }catch(e){}
}
let examSaveTimer = null;
$("#examArea").addEventListener("input", () => {
  const p = exam.problems[exam.cur]; if(p) exam.codes[p.id] = $("#examArea").value;
  clearTimeout(examSaveTimer);
  examSaveTimer = setTimeout(saveExamDraft, 900);
});
$("#examRun").addEventListener("click", async () => {
  const p = exam.problems[exam.cur];
  if(!p || exam.running) return;
  exam.running = true;
  $("#examRes").textContent = "判题中…";
  try{
    const d = await api("/api/exam/run", {exam_id:exam.id, problem_id:p.id, code:$("#examArea").value});
    $("#examRes").textContent = "通过 " + d.passed + "/" + d.total + " · 通过率 " + d.pass_rate + "%" +
      (d.failed_indexes && d.failed_indexes.length ? " · 失败用例 " + d.failed_indexes.join(",") : "");
  }catch(e){ $("#examRes").textContent = "错误：" + e.message; }
  finally{ exam.running = false; }
});
async function doExamSubmit(){
  if(!exam.id || exam.submitting) return;
  exam.submitting = true;
  await saveExamDraft();
  try{
    const answers = exam.problems.map(p => ({problem_id:p.id, code: exam.codes[p.id] || ""}));
    const d = await api("/api/exam/submit", {exam_id:exam.id, answers});
    clearInterval(exam.timer);
    let html = '<div class="donebox"><b>得分 ' + d.score + '</b> · ' + d.passed + '/' + d.total + ' 通过' +
      (d.late ? ' · 超时提交' : '') + '</div>';
    if(d.xp_gained) html += '<div class="donebox">+' + d.xp_gained + ' XP</div>';
    (d.new_badges || []).forEach(b => { html += '<div class="donebox">解锁徽章：' + esc(b.name) + '</div>'; });
    html += '<div class="mfoot"><button class="btn" id="examCoachBtn">生成复盘报告</button>' +
      '<button class="btn primary" id="examClose">关闭</button></div>';
    openModal("考试结果", html);
    $("#examClose").onclick = () => { closeModal(); closeExam(); refresh(true); };
    $("#examCoachBtn").onclick = () => coachReport("exam", exam.id, "考试复盘 #" + exam.id);
  }catch(e){ toast(e.message); exam.submitting = false; }
}
$("#examSubmit").addEventListener("click", async () => {
  if(!exam.id || exam.submitting) return;
  if(!confirm("确定交卷？交卷后不能再修改。")) return;
  await doExamSubmit();
});
function tickExam(){
  if(!exam.deadline) return;
  const left = Math.max(0, Math.floor((exam.deadline.getTime() - Date.now())/1000));
  $("#examClock").textContent = fmtClock(left);
  if(left <= 0){
    $("#examClock").textContent = "超时，自动交卷中…";
    doExamSubmit();
  }
}

/* ---------------- 手撕面试（P4） ---------------- */
const iv = {id:null, problem:null, deadline:null, timer:null, running:false, outlineStart:0, submitting:false};
function openInterview(){
  $("#interviewShell").classList.remove("hidden");
  document.body.style.overflow = "hidden";
  $("#interviewConfig").classList.remove("hidden");
  $("#interviewOutline").classList.add("hidden");
  $("#interviewBody").classList.add("hidden");
}
function closeInterview(){
  clearInterval(iv.timer);
  $("#interviewShell").classList.add("hidden");
  document.body.style.overflow = "";
}
$("#interviewBack").addEventListener("click", () => { if(confirm("退出面试？本场将作废。")) closeInterview(); });
$("#interviewStartBtn").addEventListener("click", async () => {
  try{
    const d = await api("/api/interview/start", {
      minutes:Number($("#interviewMinutes").value), difficulty:$("#interviewDiff").value
    });
    iv.id = d.interview_id; iv.problem = d.problem;
    iv.deadline = new Date(d.deadline.replace(" ","T"));
    $("#interviewConfig").classList.add("hidden");
    $("#interviewOutline").classList.remove("hidden");
    $("#outlineText").value = "";
    $("#outlineText").focus();
    iv.outlineStart = Date.now();
    iv.timer = setInterval(tickInterview, 1000);
    tickInterview();
  }catch(e){ toast(e.message); }
});
$("#outlineSubmit").addEventListener("click", async () => {
  const outline = $("#outlineText").value.trim();
  const sec = Math.round((Date.now() - iv.outlineStart)/1000);
  try{
    await api("/api/interview/outline", {interview_id:iv.id, outline_text:outline, outline_sec:sec});
    $("#interviewOutline").classList.add("hidden");
    $("#interviewBody").classList.remove("hidden");
    $("#interviewTitle").textContent = "#" + iv.problem.id + " " + iv.problem.title;
    $("#interviewStmt").innerHTML = '<div class="md">' + iv.problem.statement_html + '</div>';
    $("#interviewArea").value = "";
    $("#interviewArea").focus();
  }catch(e){ toast(e.message); }
});
$("#interviewRun").addEventListener("click", async () => {
  if(!iv.id || iv.running) return;
  iv.running = true;
  $("#interviewRes").textContent = "判题中…";
  try{
    const d = await api("/api/interview/run", {interview_id:iv.id, code:$("#interviewArea").value});
    $("#interviewRes").textContent = "通过 " + d.passed + "/" + d.total + " · 通过率 " + d.pass_rate + "%" +
      (d.failed_indexes && d.failed_indexes.length ? " · 失败用例 " + d.failed_indexes.join(",") : "");
  }catch(e){ $("#interviewRes").textContent = "错误：" + e.message; }
  finally{ iv.running = false; }
});
async function doInterviewSubmit(){
  if(!iv.id || iv.submitting) return;
  iv.submitting = true;
  try{
    const d = await api("/api/interview/submit", {interview_id:iv.id, code:$("#interviewArea").value});
    clearInterval(iv.timer);
    let html = '<div class="donebox"><b>通过率 ' + d.pass_rate + '%</b> · ' + d.passed + '/' + d.total +
      ' · 用时 ' + minutes(d.elapsed_sec) + ' 分钟 · 运行 ' + d.runs + ' 次</div>' +
      '<div class="donebox"><b>面试印象分 ' + d.impression + '</b></div>';
    if(d.xp_gained) html += '<div class="donebox">+' + d.xp_gained + ' XP</div>';
    (d.new_badges || []).forEach(b => { html += '<div class="donebox">解锁徽章：' + esc(b.name) + '</div>'; });
    html += '<div id="followupBox"><div class="field"><label>追问：请讲一下你的时间/空间复杂度与边界处理</label>' +
      '<textarea id="followupA" rows="3"></textarea></div></div>' +
      '<div class="mfoot"><button class="btn ghost" id="interviewClose">关闭</button>' +
      '<button class="btn" id="ivFollowCoach">教练追问（3 题）</button>' +
      '<button class="btn" id="ivCoachBtn">复盘报告</button>' +
      '<button class="btn primary" id="followupSubmit">提交追问</button></div>';
    openModal("面试结果", html);
    $("#interviewClose").onclick = () => { closeModal(); closeInterview(); refresh(true); };
    $("#followupSubmit").onclick = async () => {
      try{
        await api("/api/interview/followup", {interview_id:iv.id, answer:$("#followupA").value});
        toast("追问已记录");
        $("#followupSubmit").disabled = true;
      }catch(e){ toast(e.message); }
    };
    $("#ivCoachBtn").onclick = () => coachReport("interview", iv.id, "面试复盘 #" + iv.id);
    $("#ivFollowCoach").onclick = async () => {
      if(!(await ensureCoachConsent())) return;
      try{
        const fq = await api("/api/coach/followups", {interview_id: iv.id});
        const box = $("#followupBox");
        box.innerHTML = fq.questions.map((q, i) =>
          '<div class="field"><label>' + esc(q) + '</label><textarea rows="2" data-q="' + i + '"></textarea></div>').join("") +
          '<div class="mfoot"><button class="btn primary" id="fuSubmitAll">提交全部回答</button></div>';
        box.querySelector("#fuSubmitAll").onclick = async () => {
          let ok = 0;
          for(const ta of box.querySelectorAll("textarea")){
            const a = ta.value.trim();
            if(!a) continue;
            try{
              const r = await api("/api/interview/followup", {interview_id:iv.id,
                question:fq.questions[Number(ta.dataset.q)], answer:a});
              ta.insertAdjacentHTML("afterend", '<div class="codestate">得分 ' + r.score +
                (r.comment ? ' · ' + esc(r.comment) : '') + '</div>');
              ok++;
            }catch(e){ toast(e.message); }
          }
          if(ok) toast("已提交 " + ok + " 条追问回答");
        };
      }catch(e){ toast(e.message); }
    };
  }catch(e){ toast(e.message); iv.submitting = false; }
}
$("#interviewSubmit").addEventListener("click", async () => {
  if(!iv.id || iv.submitting) return;
  if(!confirm("确定提交并结束面试？")) return;
  await doInterviewSubmit();
});
function tickInterview(){
  if(!iv.deadline) return;
  const left = Math.max(0, Math.floor((iv.deadline.getTime() - Date.now())/1000));
  $("#interviewClock").textContent = fmtClock(left);
  if(left <= 0){
    $("#interviewClock").textContent = "超时，自动提交中…";
    doInterviewSubmit();
  }
}

function renderItems(){
  const box = $("#items");
  if(!state.items.length){
    box.innerHTML = '<div class="empty">今天没有待办。可能已经全部完成，或计划还没生成。</div>';
    return;
  }
  box.innerHTML = state.items.map(i => {
    const st = STATUS[i.status] || STATUS.pending;
    const res = itemResult(i);
    const dot = i.status === "done" ? "done" : (i.status === "doing" ? "doing" : (i.status === "unfinished" ? "unfinished" : ""));
    const sub = [
      i.kind === "new" ? "新题" : "复习",
      i.group, i.difficulty,
      i.hints_used ? ("提示 " + i.hints_used + "/2") : "",
      i.viewed_reference ? "已看参考" : "",
      res && RESULT[res] ? RESULT[res][0] : ""
    ].filter(Boolean).join(" · ");
    return '<div class="item ' + i.status + (i.id === selectedId ? ' sel' : '') + '" data-id="' + i.id + '">' +
      '<div class="time">' + esc(i.planned_start) + '<span>' + esc(i.planned_end) + '</span></div>' +
      '<div class="dot ' + dot + '"></div>' +
      '<div><div class="ititle">' + esc(i.title) + '<em>#' + i.problem_id + '</em></div>' +
      '<div class="isub">' + esc(sub) + '</div></div>' +
      '<div><span class="pill ' + st[1] + '">' + st[0] + '</span></div>' +
      '</div>';
  }).join("");
  box.querySelectorAll(".item").forEach(el => {
    el.addEventListener("click", () => { selectedId = Number(el.dataset.id); renderItems(); renderTimer(); });
  });
}

function renderTimer(){
  const card = $("#timerCard");
  const i = currentItem();
  if(!i){ card.innerHTML = '<div class="empty">今天没有安排。可以在设置里重排计划，或直接去写题。</div>'; updateQuick(); return; }
  const st = STATUS[i.status] || STATUS.pending;
  const res = itemResult(i);
  const sess = i.session || {};
  const limit = (sess.limit_minutes || i.limit_minutes || (i.kind === "new" ? 25 : 15)) * 60;
  const started = parseDT(sess.started_at);
  const elapsed = sess.ended_at ? (sess.elapsed_sec || 0) : (started ? (Date.now() - started.getTime())/1000 : 0);
  const over = elapsed > limit;
  const extras = [
    i.kind === "new" ? "新题 25 分钟" : "复习 15 分钟",
    i.review_dates && i.review_dates.length ? ("待复习 " + i.review_dates.join(" / ")) : "",
    i.hints_used ? ("已用提示 " + i.hints_used + "/2") : "",
    i.viewed_reference ? "已看过参考题解" : ""
  ].filter(Boolean).join(" · ");

  let html = '<div class="thead"><div>' +
    '<span class="kicker">' + (i.id === state.current_item_id ? "正在计时" : "选中题目") + '</span>' +
    '<h2>#' + i.problem_id + ' ' + esc(i.title) + '</h2>' +
    '<div class="meta">' + esc(i.group) + ' · ' + esc(i.difficulty) + ' · ' + esc(i.planned_start) + '–' + esc(i.planned_end) + '</div>' +
    '</div><span class="pill ' + st[1] + '">' + st[0] + '</span></div>' +
    '<div class="clock' + (over ? " over" : "") + '"><b id="clockMain">' + fmtClock(elapsed) + '</b>' +
    '<span>' + (over ? "已超时 " : "已用时 / 上限 ") + fmtClock(limit) + '</span></div>' +
    '<div class="tbar' + (over ? " over" : "") + '"><i id="tbarFill" style="width:' + Math.min(100, elapsed*100/limit) + '%"></i></div>';

  if(i.status === "done" && res){
    html += '<div class="donebox"><b>' + (RESULT[res] ? RESULT[res][0] : "已完成") + '</b>' +
      ' · 用时 ' + minutes(sess.elapsed_sec || elapsed) + ' 分钟' +
      (i.note ? '<br>备注：' + esc(i.note) : '') + '</div>';
  } else if(i.status === "unfinished"){
    html += '<div class="donebox" style="background:rgba(248,113,113,.06);border-color:rgba(248,113,113,.25);color:#fecaca">' +
      '已标记未完成，明天会优先重新排入。<br>如果还想继续，可以重新开始计时。</div>';
  } else {
    html += '<div class="tip" style="margin-top:10px">' + esc(extras) + '</div>';
  }

  html += '<div class="actions">';
  if(i.status === "pending" || i.status === "unfinished"){
    html += '<button class="btn primary" data-act="start">开始计时</button>';
  }
  if(i.status !== "done"){
    html += '<button class="btn primary" data-act="code">写代码</button>';
    html += '<button class="btn" data-act="finish">完成本题</button>';
  }
  html += '<button class="btn ghost" data-act="statement">题面</button>';
  html += '<button class="btn ghost" data-act="hint">提示</button>';
  html += '<button class="btn ghost" data-act="reference">参考答案</button>';
  html += '<button class="btn ghost" data-act="check">运行用例</button>';
  html += '</div>';
  card.innerHTML = html;
  card.querySelectorAll("[data-act]").forEach(el => el.addEventListener("click", () => act(el.dataset.act, i)));
  updateQuick();
}

function updateQuick(){
  const has = !!currentItem();
  ["#btnCodeQuick","#btnStatementQuick","#btnHintQuick","#btnRefQuick"].forEach(s => { $(s).disabled = !has; });
}

function renderRecent(){
  const box = $("#recent");
  if(!state.recent || !state.recent.length){
    box.innerHTML = '<div class="empty">还没有记录。完成第一题后会出现在这里。</div>';
    return;
  }
  box.innerHTML = state.recent.map(r => {
    const rr = RESULT[r.result] || ["—","muted"];
    return '<div class="rrow"><div><span class="t">#' + r.problem_id + ' ' + esc(r.title) + '</span>' +
      ' <span class="m">' + rr[0] + '</span></div>' +
      '<div class="m">' + esc((r.day || "").slice(5)) + ' · ' + minutes(r.elapsed_sec) + ' 分钟</div></div>';
  }).join("");
}

function tick(){
  const i = currentItem();
  if(!i || !i.session || !i.session.started_at || i.session.ended_at) return;
  const limit = (i.session.limit_minutes || i.limit_minutes || 25) * 60;
  const start = parseDT(i.session.started_at);
  const elapsed = (Date.now() - start.getTime())/1000;
  const main = $("#clockMain"), fill = $("#tbarFill");
  if(main) main.textContent = fmtClock(elapsed);
  if(fill) fill.style.width = Math.min(100, elapsed*100/limit) + "%";
}

async function refresh(silent){
  if(busy) return;
  try{
    const data = await fetch("/api/state", {cache:"no-store"}).then(r => r.json());
    if(data.ok === false) throw new Error(data.error || "加载失败");
    state = data.state;
    lastRefresh = Date.now();
    if(selectedId && !state.items.some(i => i.id === selectedId)) selectedId = null;
    render();
  }catch(e){
    if(!silent) toast("连接训练器失败：" + e.message);
  }
}

function openModal(title, html, wide){
  $("#modalTitle").textContent = title;
  $("#modalBody").innerHTML = html;
  document.querySelector(".modal").classList.toggle("wide", !!wide);
  $("#overlay").classList.remove("hidden");
}
function closeModal(){
  $("#overlay").classList.add("hidden");
  document.querySelector(".modal").classList.remove("wide");
}
$("#modalClose").addEventListener("click", closeModal);
$("#overlay").addEventListener("mousedown", (e) => { if(e.target.id === "overlay") closeModal(); });
document.addEventListener("keydown", (e) => {
  if(e.key !== "Escape") return;
  if(!$("#overlay").classList.contains("hidden")){ closeModal(); return; }
  if(!$("#ws").classList.contains("hidden")) closeWorkspace();
});

async function act(kind, item){
  if(kind === "start") return startItem(item);
  if(kind === "finish") return openFinish(item);
  if(kind === "statement") return openStatement(item);
  if(kind === "hint") return openHint(item);
  if(kind === "reference") return openReference(item);
  if(kind === "check") return openWorkspace(item, true);
  if(kind === "code") return openWorkspace(item);
}

async function startItem(i){
  try{
    await api("/api/start", {item_id:i.id});
    toast("开始计时，专注这一题。");
    await refresh(true);
  }catch(e){ toast(e.message); }
}

function openFinish(i){
  const opts = [
    ["done","独立完成","没有看提示和参考题解"],
    ["hinted","借提示完成","看过提示，但自己写出来了"],
    ["rewritten","看题解后复现","看过参考，之后闭卷重写"],
    ["unfinished","未完成","明天优先重新安排"]
  ];
  const html = '<div class="tip" style="margin-bottom:10px">按真实情况标记。标记会决定复习间隔，也会影响明天的排题优先级。</div>' +
    '<div class="opt">' + opts.map((o,idx) =>
      '<label><input type="radio" name="res" value="' + o[0] + '"' + (idx===0?" checked":"") + '>' +
      o[1] + '<small>' + o[2] + '</small></label>').join("") + '</div>' +
    '<div class="field"><label>备注（可选）：卡在哪里、下次注意什么</label>' +
    '<textarea id="finishNote" rows="3" placeholder="例如：边界条件漏了，下次先想空数组"></textarea></div>' +
    '<div class="mfoot"><button class="btn" id="finishCancel">取消</button>' +
    '<button class="btn primary" id="finishSubmit">确认标记</button></div>';
  openModal("完成 #" + i.problem_id + " " + i.title, html);
  $("#finishCancel").onclick = closeModal;
  $("#finishSubmit").onclick = async () => {
    const result = document.querySelector('input[name="res"]:checked').value;
    const note = $("#finishNote").value.trim();
    try{
      const r = await api("/api/finish", {item_id:i.id, result, note});
      closeModal();
      toast("已记录：" + (RESULT[r.result] ? RESULT[r.result][0] : r.result));
      if(r.xp_gained) toast("+" + r.xp_gained + " XP");
      (r.new_badges || []).forEach(b => toast("解锁徽章：" + b.name));
      selectedId = i.id;
      await refresh(true);
    }catch(e){ toast(e.message); }
  };
}

async function openStatement(i){
  try{
    const data = await api("/api/statement?id=" + i.problem_id);
    openModal("#" + i.problem_id + " " + i.title, '<div class="md">' + data.html + '</div>');
  }catch(e){ toast(e.message); }
}

async function openHint(i){
  try{
    const data = await api("/api/hint", {problem_id:i.problem_id, level:1});
    showHint(i, data);
  }catch(e){ toast(e.message); }
}
function showHint(i, data){
  const more = data.level < data.total;
  const html = '<div class="hintbox">提示 ' + data.level + ' / ' + data.total + '<br><br>' + esc(data.hint) + '</div>' +
    '<div class="mfoot">' +
    (more ? '<button class="btn" id="hintMore">再给一条提示</button>' : '') +
    '<button class="btn ghost" id="hintRef">直接看参考题解</button>' +
    '<button class="btn primary" id="hintOk">知道了</button></div>';
  openModal("提示 · " + i.title, html);
  $("#hintOk").onclick = closeModal;
  if(more) $("#hintMore").onclick = async () => {
    try{
      const d = await api("/api/hint", {problem_id:i.problem_id, level:data.level + 1});
      showHint(i, d); refresh(true);
    }catch(e){ toast(e.message); }
  };
  $("#hintRef").onclick = () => openReference(i);
  refresh(true);
}

async function openReference(i){
  const gate = '<div class="gate"><b>先想清楚再看。</b>看参考题解会把这题记为“看题解后复现”，' +
    '1 天和 4 天后各复习一次。<br>建议先写一版能跑通思路的代码，再对照差距。</div>' +
    '<div class="mfoot"><button class="btn" id="refCancel">再想想</button>' +
    '<button class="btn danger" id="refOpen">打开参考题解</button></div>';
  openModal("参考答案 · " + i.title, gate);
  $("#refCancel").onclick = closeModal;
  $("#refOpen").onclick = async () => {
    try{
      const d = await api("/api/reference", {problem_id:i.problem_id});
      const html = '<div class="gate">已记录为看过参考。完成时请选择“看题解后复现”，并在明天闭卷重写一遍。</div>' +
        '<div style="display:flex;justify-content:flex-end;gap:8px;margin-bottom:9px">' +
        '<button class="btn ghost" id="copyRef">复制代码</button></div>' +
        '<pre class="code">' + esc(d.code) + '</pre>' +
        '<div class="mfoot"><button class="btn primary" id="refDone">关闭</button></div>';
      openModal("参考答案 · " + i.title, html);
      $("#refDone").onclick = closeModal;
      $("#copyRef").onclick = async () => {
        try{ await navigator.clipboard.writeText(d.code); toast("已复制"); }
        catch(e){ toast("复制失败，请手动选择"); }
      };
      refresh(true);
    }catch(e){ toast(e.message); }
  };
}

/* ---------------- 写代码工作台 ---------------- */
const ws = {
  pid:null, item:null, mode:"acm", dirty:false, cases:[], results:{}, best:{},
  file:"", errLine:0, pcTimer:null, saveTimer:null, pcSeq:0, running:false, resetArmed:false, free:false,
  coachBusy:false
};
const wsArea = $("#wsArea"), wsHl = $("#wsHl"), wsGutter = $("#wsGutter");

/* 右栏 tab：用例结果 / 教练点评 */
function setWsRightTab(t){
  document.querySelectorAll("#wsRightTabs .tab").forEach(b => b.classList.toggle("on", b.dataset.rt === t));
  $("#wsCasesPane").classList.toggle("hidden", t !== "cases");
  $("#wsCoachPane").classList.toggle("hidden", t !== "coach");
  if(t === "coach") refreshCoachProvider();
}
document.querySelectorAll("#wsRightTabs .tab").forEach(b =>
  b.addEventListener("click", () => setWsRightTab(b.dataset.rt)));
async function refreshCoachProvider(){
  try{
    coachCfg = await api("/api/coach/config");
    const names = {local:"本地规则版", http:"HTTP 模型", dsh:"dsh"};
    $("#wsCoachProvider").textContent = "当前后端：" + (names[coachCfg.provider] || coachCfg.provider) +
      (coachCfg.key_set ? " · key " + coachCfg.key_mask : "") +
      " · 今日调用 " + coachCfg.calls_today + "/" + coachCfg.max_per_day;
  }catch(e){ $("#wsCoachProvider").textContent = ""; }
}
$("#wsCoachBtn").addEventListener("click", async () => {
  if(!ws.pid || ws.coachBusy) return;
  if(!(await ensureCoachConsent())) return;
  ws.coachBusy = true;
  const btn = $("#wsCoachBtn"); btn.disabled = true;
  $("#wsCoachState").innerHTML = '<span class="spin"></span>先运行用例，再请教练点评（最长约 90 秒）…';
  try{
    const d = await api("/api/coach/review", {problem_id:ws.pid, mode:ws.mode, code:wsArea.value});
    $("#wsCoachOut").innerHTML = d.content_html;
    renderCoachAdj(d.adjustments, $("#wsCoachAdj"));
    $("#wsCoachState").textContent = (d.cached ? "缓存命中 · " : "") + "后端 " + d.provider +
      " · 本次通过率 " + (d.metrics ? d.metrics.pass_rate : "?") + "%";
    if(d.note) toast(d.note);
    if(d.fingers && d.fingers.length) toast("教练归因：" + d.fingers.map(t => FINGER_LABEL[t] || t).join("、"));
  }catch(e){ $("#wsCoachState").textContent = ""; toast(e.message); }
  finally{ ws.coachBusy = false; btn.disabled = false; }
});

const PY_TOKEN = /(#[^\n]*)|("{3}[\s\S]*?(?:"{3}|$)|'{3}[\s\S]*?(?:'{3}|$)|"(?:\\.|[^"\\\n])*(?:"|$)|'(?:\\.|[^'\\\n])*(?:'|$))|\b(def|class|return|if|elif|else|for|while|in|not|and|or|is|import|from|as|with|try|except|finally|raise|yield|lambda|pass|break|continue|global|nonlocal|assert|del|async|await)\b|\b(None|True|False)\b|\b(print|len|range|enumerate|zip|map|filter|sorted|sum|min|max|abs|int|str|float|list|dict|set|tuple|bool|isinstance|getattr|setattr|hasattr|super|iter|next|reversed|any|all|divmod|pow|round|ord|chr|hex|bin|format|input|open|type|id|hash|callable|vars|dir|self)\b|(@[A-Za-z_]\w*)|\b(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?j?)\b|\b([A-Za-z_]\w*)(?=\s*\()/g;
function hl(code){
  let out = "", last = 0, m;
  PY_TOKEN.lastIndex = 0;
  while((m = PY_TOKEN.exec(code))){
    out += esc(code.slice(last, m.index));
    const cls = m[1]?"c":m[2]?"s":m[3]?"k":m[4]?"b":m[5]?"u":m[6]?"d":m[7]?"n":"f";
    out += '<span class="tk-' + cls + '">' + esc(m[0]) + "</span>";
    last = m.index + m[0].length;
    if(m[0].length === 0) PY_TOKEN.lastIndex++;
  }
  return out + esc(code.slice(last));
}
function edSync(){
  wsHl.scrollTop = wsArea.scrollTop; wsHl.scrollLeft = wsArea.scrollLeft;
  wsGutter.scrollTop = wsArea.scrollTop;
}
function edRender(){
  const code = wsArea.value;
  wsHl.innerHTML = hl(code) + "\n";
  const n = code.split("\n").length;
  let g = "";
  for(let i=1;i<=n;i++) g += "<div" + (i === ws.errLine ? ' class="err"' : "") + ">" + i + "</div>";
  wsGutter.innerHTML = g;
  edSync();
}
function edPos(){
  const upto = wsArea.value.slice(0, wsArea.selectionStart).split("\n");
  $("#wsPos").textContent = "行 " + upto.length + "，列 " + (upto[upto.length-1].length + 1) + " · 共 " + wsArea.value.split("\n").length + " 行";
}
function fireInput(){ wsArea.dispatchEvent(new Event("input")); }
function nowTime(){ return new Date().toLocaleTimeString("zh-CN", {hour12:false}); }

function setPc(cls, text){
  const el = $("#wsPc");
  el.className = "pcchip" + (cls ? " " + cls : "");
  el.innerHTML = "<i></i>" + esc(text);
}
function schedulePc(){
  clearTimeout(ws.pcTimer);
  setPc("busy", "预编译中…");
  ws.pcTimer = setTimeout(runPc, 400);
}
async function runPc(){
  const seq = ++ws.pcSeq;
  try{
    const d = (await api("/api/precompile", {code: wsArea.value})).compile;
    if(seq !== ws.pcSeq) return;
    if(d.ok){ ws.errLine = 0; setPc("ok", "已编译 · " + d.ms + "ms"); }
    else { ws.errLine = d.error.line || 0; setPc("err", "语法错误 · 第 " + d.error.line + " 行 " + d.error.msg); }
    edRender();
  }catch(e){ if(seq === ws.pcSeq) setPc("", "预编译不可用"); }
}
$("#wsPc").addEventListener("click", () => {
  if(!ws.errLine) return;
  const lines = wsArea.value.split("\n");
  let pos = 0;
  for(let i=0;i<Math.min(ws.errLine-1, lines.length);i++) pos += lines[i].length + 1;
  wsArea.focus();
  wsArea.setSelectionRange(pos, pos + (lines[ws.errLine-1]||"").length);
  wsArea.scrollTop = Math.max(0, (ws.errLine-4) * 21);
  edSync(); edPos();
});

async function flushSave(silent){
  clearTimeout(ws.saveTimer);
  if(!ws.pid || !ws.dirty) return true;
  try{
    const d = await api("/api/code", {problem_id:ws.pid, mode:ws.mode, code:wsArea.value});
    ws.dirty = false; ws.file = d.file;
    $("#wsFile").textContent = d.file;
    $("#wsSaveState").textContent = (silent ? "已自动保存 " : "已保存 ") + nowTime();
    return true;
  }catch(e){
    $("#wsSaveState").textContent = "保存失败：" + e.message;
    if(!silent) toast(e.message);
    return false;
  }
}
function scheduleSave(){
  clearTimeout(ws.saveTimer);
  ws.saveTimer = setTimeout(() => flushSave(true), 900);
}

function setModeButtons(){
  document.querySelectorAll("#wsModes button").forEach(b => b.classList.toggle("on", b.dataset.mode === ws.mode));
}
function loadCode(d){
  wsArea.value = d.code;
  ws.dirty = false; ws.file = d.file; ws.errLine = 0;
  $("#wsFile").textContent = d.file;
  $("#wsSaveState").textContent = "就绪 · 整份文件可删改";
  $("#wsModeDoc").textContent = ws.mode === "acm"
    ? "完整程序：main + 输入输出 + 全部辅助函数，均可删改"
    : "力扣签名：class Solution / 设计类，节点类可删改";
  edRender(); edPos(); renderResults(); schedulePc();
}
async function openWorkspace(i, autorun){
  ws.item = i; ws.pid = i.problem_id;
  ws.results = {}; ws.best = {}; ws.errLine = 0; ws.running = false;
  ws.free = !!i.free;
  $("#ws").classList.remove("hidden");
  document.body.style.overflow = "hidden";
  $("#wsTitle").textContent = "#" + i.problem_id + " " + i.title;
  $("#wsDiff").textContent = i.difficulty || "";
  $("#wsMetrics").classList.add("hidden");
  $("#wsCases").innerHTML = '<div class="empty"><span class="spin"></span>正在加载代码与官方用例…</div>';
  $("#wsCoachOut").innerHTML = ""; $("#wsCoachAdj").innerHTML = ""; $("#wsCoachState").textContent = "";
  setWsRightTab("cases");
  setPc("", "预编译待命");
  try{
    const d = await api("/api/code?id=" + i.problem_id);
    ws.mode = d.mode; ws.cases = d.cases;
    if(d.best) ws.best[d.mode] = d.best;
    setModeButtons(); loadCode(d);
    wsArea.focus();
    if(autorun) wsRunAll();
  }catch(e){ toast(e.message); closeWorkspace(); }
}
async function switchMode(m){
  if(m === ws.mode || !ws.pid) return;
  await flushSave(true);
  try{
    const d = await api("/api/code?id=" + ws.pid + "&mode=" + m);
    ws.mode = m; ws.cases = d.cases;
    if(d.best) ws.best[m] = d.best;
    setModeButtons(); loadCode(d);
    wsArea.focus();
  }catch(e){ toast(e.message); }
}
document.querySelectorAll("#wsModes button").forEach(b =>
  b.addEventListener("click", () => switchMode(b.dataset.mode)));

async function closeWorkspace(){
  clearTimeout(ws.pcTimer);
  await flushSave(true);
  $("#ws").classList.add("hidden");
  document.body.style.overflow = "";
  ws.pid = null;
  refresh(true);
}
$("#wsBack").addEventListener("click", closeWorkspace);
$("#wsStatement").addEventListener("click", () => { if(ws.item) openStatement(ws.item); });
$("#wsSave").addEventListener("click", async () => { if(await flushSave(false)) toast("代码已保存"); });
$("#wsReset").addEventListener("click", async () => {
  const btn = $("#wsReset");
  if(!ws.resetArmed){
    ws.resetArmed = true;
    btn.textContent = "确认重置？"; btn.classList.add("danger");
    setTimeout(() => { ws.resetArmed = false; btn.textContent = "重置模板"; btn.classList.remove("danger"); }, 3000);
    return;
  }
  ws.resetArmed = false; btn.textContent = "重置模板"; btn.classList.remove("danger");
  try{
    const d = await api("/api/reset_code", {problem_id:ws.pid, mode:ws.mode});
    wsArea.value = d.code; ws.dirty = false;
    delete ws.results[ws.mode];
    edRender(); edPos(); renderResults(); schedulePc();
    $("#wsSaveState").textContent = "已重置为预生成模板";
    toast("已重置为预生成模板");
  }catch(e){ toast(e.message); }
});

function ringHtml(m){
  const pct = m.pass_rate, C = 2 * Math.PI * 34;
  const color = pct >= 100 ? "#4ade80" : pct >= 50 ? "#f5b64a" : "#f87171";
  return '<div class="ringbox"><svg viewBox="0 0 84 84" width="92" height="92">' +
    '<circle cx="42" cy="42" r="34" fill="none" stroke="#152540" stroke-width="8"/>' +
    '<circle cx="42" cy="42" r="34" fill="none" stroke="' + color + '" stroke-width="8" stroke-linecap="round" ' +
    'stroke-dasharray="' + (C * pct / 100).toFixed(1) + ' ' + C.toFixed(1) + '" transform="rotate(-90 42 42)"/>' +
    '<text x="42" y="40" text-anchor="middle" fill="' + color + '" font-size="16" font-weight="700">' + pct + '%</text>' +
    '<text x="42" y="55" text-anchor="middle" fill="#61748f" font-size="8.5">通过率</text></svg></div>';
}
function statsHtml(m){
  return '<div class="mgrid">' +
    '<div class="mcell ok"><b>' + m.passed + '</b><span>通过</span></div>' +
    '<div class="mcell warn"><b>' + m.failed + '</b><span>未通过</span></div>' +
    '<div class="mcell bad"><b>' + m.errors + '</b><span>错误</span></div>' +
    '<div class="mcell"><b>' + m.total + '</b><span>用例总数</span></div>' +
    '<div class="mcell wide"><b>' + m.total_ms + ' ms</b><span>总耗时 · 平均 ' + m.avg_ms + ' ms · 最大 ' + m.max_ms + ' ms</span></div>' +
    '</div>' + (m.interrupted ? '<div class="casenote">判题进程超时被终止，部分用例没有跑完。</div>' : '');
}
function caseRow(c, row){
  const st = row ? row.status : "official";
  const label = {pass:"通过", fail:"未通过", error:"运行错误", timeout:"超时", official:"官方用例"}[st] || st;
  const cls = {pass:"ok", fail:"warn", error:"bad", timeout:"bad", official:"info"}[st] || "muted";
  const input = row ? row.input : c.input;
  const expected = row ? row.expected : c.expected;
  const note = (row && row.note) || c.note || "";
  let body = '<div class="io"><label>输入</label><pre>' + esc(input) + '</pre></div>' +
    '<div class="io"><label>期望输出</label><pre>' + esc(expected) + '</pre></div>';
  if(row){
    body += '<div class="io"><label>你的输出</label><pre>' + esc(row.actual || "（无输出）") + '</pre></div>';
    if(row.detail) body += '<div class="casedetail">' + esc(row.detail) + '</div>';
  }
  if(note) body += '<div class="casenote">' + esc(note) + '</div>';
  return '<div class="case ' + (row ? (row.ok ? "good" : "bad") : "") + '">' +
    '<div class="casehead"><span>用例 ' + (c.index || "") + '<span class="pill ' + cls + '">' + label + '</span></span>' +
    '<span class="casems">' + (row ? row.ms + " ms" : "") + '</span></div>' +
    '<div class="casebody">' + body + '</div></div>';
}
function bindCases(){
  document.querySelectorAll("#wsCases .casehead").forEach(h =>
    h.addEventListener("click", () => h.parentElement.classList.toggle("open")));
}
function renderResults(){
  const r = ws.results[ws.mode];
  const best = ws.best[ws.mode];
  const bestEl = $("#wsBest");
  bestEl.textContent = best ? ("最佳 " + best.pass_rate + "% · 已运行 " + best.runs + " 次") : "尚未运行";
  bestEl.className = "pill " + (best ? (best.pass_rate >= 100 ? "ok" : "warn") : "muted");
  const box = $("#wsCases");
  if(!r){
    $("#wsMetrics").classList.add("hidden");
    box.innerHTML = '<div class="caseintro">官方用例 <b>' + ws.cases.length + '</b> 个 · 与力扣一致，一个不减。' +
      '点「运行全部用例」开始判题；展开任意用例可查看输入与期望输出。</div>' +
      ws.cases.map(c => caseRow(c, null)).join("");
    bindCases();
    return;
  }
  const m = r.metrics;
  const met = $("#wsMetrics");
  met.classList.remove("hidden");
  met.innerHTML = ringHtml(m) + statsHtml(m);
  box.innerHTML = r.results.map((row, idx) => caseRow(ws.cases[idx] || {index:row.index}, row)).join("");
  bindCases();
  const bad = box.querySelector(".case.bad");
  if(bad) bad.classList.add("open");
}
async function wsRunAll(){
  if(ws.running || !ws.pid) return;
  ws.running = true;
  const btn = $("#wsRun"), old = btn.innerHTML;
  btn.disabled = true; btn.innerHTML = '<span class="spin"></span>判题中…';
  $("#wsCases").innerHTML = '<div class="empty"><span class="spin"></span>正在隔离子进程里运行 ' +
    ws.cases.length + ' 个官方用例，最长约 30 秒…</div>';
  try{
    const d = await api("/api/run", {problem_id:ws.pid, mode:ws.mode, code:wsArea.value,
      context: ws.free ? "free" : "plan"});
    ws.dirty = false;
    ws.results[ws.mode] = d;
    if(d.best) ws.best[ws.mode] = d.best;
    $("#wsSaveState").textContent = "已保存 · 判题完成 " + nowTime();
    renderResults();
    const m = d.metrics;
    toast(m.passed === m.total
      ? "全部通过 " + m.passed + "/" + m.total + " · 总耗时 " + m.total_ms + "ms"
      : "通过 " + m.passed + "/" + m.total + " · 通过率 " + m.pass_rate + "%");
    if(d.xp_gained) toast("+" + d.xp_gained + " XP");
    (d.new_badges || []).forEach(b => toast("解锁徽章：" + b.name));
    if(d.fingers && d.fingers.length) toast("失败归因：" + d.fingers.map(t => FINGER_LABEL[t] || t).join("、"));
  }catch(e){
    toast(e.message);
    renderResults();
  }finally{
    ws.running = false; btn.disabled = false; btn.innerHTML = old;
  }
}
$("#wsRun").addEventListener("click", wsRunAll);

wsArea.addEventListener("input", () => {
  ws.dirty = true;
  $("#wsSaveState").textContent = "有未保存改动";
  edRender(); edPos(); scheduleSave(); schedulePc();
});
wsArea.addEventListener("scroll", edSync);
wsArea.addEventListener("keyup", edPos);
wsArea.addEventListener("click", edPos);
wsArea.addEventListener("keydown", (e) => {
  const ta = wsArea, v = ta.value, s = ta.selectionStart, en = ta.selectionEnd;
  if(e.key === "Tab"){
    e.preventDefault();
    const ls = v.lastIndexOf("\n", s - 1) + 1;
    if(s !== en && v.slice(s, en).includes("\n")){
      const le = v.indexOf("\n", en);
      const end = le === -1 ? v.length : le;
      const out = v.slice(ls, end).split("\n")
        .map(l => e.shiftKey ? l.replace(/^ {1,4}/, "") : "    " + l).join("\n");
      ta.setRangeText(out, ls, end, "select");
    } else if(e.shiftKey){
      const m = v.slice(ls).match(/^ {1,4}/);
      if(m) ta.setRangeText("", ls, ls + m[0].length, "end");
    } else {
      ta.setRangeText("    ", s, en, "end");
    }
    fireInput();
  } else if(e.key === "Enter"){
    e.preventDefault();
    const ls = v.lastIndexOf("\n", s - 1) + 1;
    const line = v.slice(ls, s);
    const indent = (line.match(/^[ \t]*/) || [""])[0];
    const extra = /:\s*$/.test(line) ? "    " : "";
    ta.setRangeText("\n" + indent + extra, s, en, "end");
    fireInput();
  } else if((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s"){
    e.preventDefault();
    flushSave(false).then(ok => { if(ok) toast("代码已保存"); });
  } else if((e.ctrlKey || e.metaKey) && e.key === "Enter"){
    e.preventDefault();
    wsRunAll();
  }
});

function openSettings(){
  const c = state.config || {};
  const html = '<div class="grid2">' +
    '<div class="field"><label>截止日期</label><input id="cfgDeadline" type="date" value="' + esc(c.deadline) + '"></div>' +
    '<div class="field"><label>每日新题上限</label><input id="cfgMaxNew" type="number" min="1" max="12" value="' + c.max_new_per_day + '"></div>' +
    '<div class="field"><label>练习开始</label><input id="cfgStart" type="time" value="' + esc(c.session_start) + '"></div>' +
    '<div class="field"><label>练习结束</label><input id="cfgEnd" type="time" value="' + esc(c.session_end) + '"></div>' +
    '<div class="field"><label>新题分钟数</label><input id="cfgNewMin" type="number" min="5" max="60" value="' + c.new_slot_minutes + '"></div>' +
    '<div class="field"><label>复习分钟数</label><input id="cfgRevMin" type="number" min="5" max="45" value="' + c.review_slot_minutes + '"></div>' +
    '<div class="field"><label>每日复习上限</label><input id="cfgMaxRev" type="number" min="0" max="5" value="' + c.max_reviews_per_day + '"></div>' +
    '<div class="field"><label>仪表盘端口（重启生效）</label><input id="cfgPort" type="number" min="1024" max="65535" value="' + c.port + '"></div>' +
    '</div>' +
    '<label class="check"><input id="cfgNotify" type="checkbox"' + (c.notify ? " checked":"") + '>桌面提醒</label>' +
    '<label class="check"><input id="cfgOpen" type="checkbox"' + (c.open_dashboard ? " checked":"") + '>开始时自动打开仪表盘</label>' +
    '<div class="sect-head" style="margin-top:16px"><h2>Agent 教练</h2><span id="cfgCoachState">--</span></div>' +
    '<div class="grid2">' +
    '<div class="field"><label>后端</label><select id="cfgCoachProvider">' +
      '<option value="auto">auto（dsh → key → 本地）</option><option value="dsh">dsh 子进程</option>' +
      '<option value="http">HTTP（DeepSeek 等）</option><option value="local">本地规则版</option></select></div>' +
    '<div class="field"><label>模型</label><input id="cfgCoachModel" value="' + esc(c.coach_model || "deepseek-chat") + '"></div>' +
    '<div class="field"><label>Base URL</label><input id="cfgCoachBase" value="' + esc(c.coach_base_url || "https://api.deepseek.com") + '"></div>' +
    '<div class="field"><label>超时（秒）</label><input id="cfgCoachTimeout" type="number" min="10" max="300" value="' + (c.coach_timeout || 60) + '"></div>' +
    '<div class="field"><label>dsh 命令</label><input id="cfgCoachDshCmd" value="' + esc(c.coach_dsh_cmd || "dsh") + '"></div>' +
    '<div class="field"><label>dsh 参数（{prompt_file} 占位）</label><input id="cfgCoachDshArgs" value="' + esc(c.coach_dsh_args || "") + '"></div>' +
    '<div class="field"><label>每日模型调用上限</label><input id="cfgCoachMax" type="number" min="1" max="100" value="' + (c.coach_max_per_day || 10) + '"></div>' +
    '<div class="field"><label>API key（只写，不回显）</label><input id="cfgCoachKey" type="password" placeholder="留空保持不变" autocomplete="new-password"></div>' +
    '</div>' +
    '<label class="check"><input id="cfgCoachConsent" type="checkbox">同意将代码与题面发送到所配置的模型服务（仅在你点击点评/复盘时发送）</label>' +
    '<label class="check"><input id="cfgKeyClear" type="checkbox">清除已保存的 API key</label>' +
    '<div class="tip" style="margin-top:8px">改截止日期或时段后，点“保存并重排今日”，会把今天还没开始的题按新配置重新排。</div>' +
    '<div class="mfoot"><button class="btn" id="cfgCancel">取消</button>' +
    '<button class="btn primary" id="cfgSave">保存并重排今日</button></div>';
  openModal("设置", html);
  $("#cfgCoachProvider").value = c.coach_provider || "auto";
  api("/api/coach/config").then(st => {
    coachCfg = st;
    $("#cfgCoachState").textContent = "当前后端 " + st.provider +
      (st.key_set ? " · key " + st.key_mask : " · 未配置 key") +
      " · 今日调用 " + st.calls_today + "/" + st.max_per_day;
    $("#cfgCoachConsent").checked = !!st.consent;
    if(st.key_set) $("#cfgCoachKey").placeholder = "已配置（" + st.key_mask + "），留空保持不变";
  }).catch(() => { $("#cfgCoachState").textContent = "教练状态加载失败"; });
  $("#cfgCancel").onclick = closeModal;
  $("#cfgSave").onclick = async () => {
    const body = {
      deadline: $("#cfgDeadline").value,
      max_new_per_day: Number($("#cfgMaxNew").value),
      session_start: $("#cfgStart").value,
      session_end: $("#cfgEnd").value,
      new_slot_minutes: Number($("#cfgNewMin").value),
      review_slot_minutes: Number($("#cfgRevMin").value),
      max_reviews_per_day: Number($("#cfgMaxRev").value),
      port: Number($("#cfgPort").value),
      notify: $("#cfgNotify").checked,
      open_dashboard: $("#cfgOpen").checked,
      coach_provider: $("#cfgCoachProvider").value,
      coach_model: $("#cfgCoachModel").value.trim(),
      coach_base_url: $("#cfgCoachBase").value.trim(),
      coach_timeout: Number($("#cfgCoachTimeout").value),
      coach_dsh_cmd: $("#cfgCoachDshCmd").value.trim(),
      coach_dsh_args: $("#cfgCoachDshArgs").value,
      coach_max_per_day: Number($("#cfgCoachMax").value)
    };
    try{
      await api("/api/config", body);
      const keyVal = $("#cfgKeyClear").checked ? "__clear__" : $("#cfgCoachKey").value.trim();
      const consent = $("#cfgCoachConsent").checked;
      if(keyVal || consent !== (coachCfg && coachCfg.consent)){
        try{ coachCfg = await api("/api/coach/config", {api_key: keyVal, consent}); }
        catch(e){ toast("教练设置保存失败：" + e.message); }
      }
      try{ await api("/api/replan", {}); }catch(e){ toast("设置已保存；" + e.message); }
      closeModal(); toast("设置已保存"); await refresh(true);
    }catch(e){ toast(e.message); }
  };
}

async function replan(){
  if(!confirm("按当前设置重排今天还没开始的题目？已开始或已完成的题不会动。")) return;
  try{ await api("/api/replan", {}); toast("已重排"); await refresh(true); }
  catch(e){ toast(e.message); }
}

$("#btnSettings").addEventListener("click", openSettings);
$("#btnReplan").addEventListener("click", replan);
$("#btnStatementQuick").addEventListener("click", () => { const i = currentItem(); if(i) openStatement(i); });
$("#btnCodeQuick").addEventListener("click", () => { const i = currentItem(); if(i) openWorkspace(i); });
$("#btnHintQuick").addEventListener("click", () => { const i = currentItem(); if(i) openHint(i); });
$("#btnRefQuick").addEventListener("click", () => { const i = currentItem(); if(i) openReference(i); });

refresh();
setInterval(tick, 1000);
setInterval(() => { if(Date.now() - lastRefresh > 3500 && !busy) refresh(true); }, 4000);
</script>
</body>
</html>
"""


def page() -> str:
    return PAGE
