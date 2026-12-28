"""本地仪表盘页面（单文件 HTML/CSS/JS，无外部依赖）。"""
from __future__ import annotations

PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f2f8f5">
<title>Hot100 训练台</title>
<style>
/* ============================================================
   设计令牌：薄荷绿主色 · 三套字体（界面 / 展示数字 / 等宽代码）
   ============================================================ */
:root{
  color-scheme:light;
  --font-ui:"Segoe UI","Microsoft YaHei UI","PingFang SC",system-ui,-apple-system,sans-serif;
  --font-display:"Bahnschrift","Segoe UI","Microsoft YaHei UI",sans-serif;
  --font-mono:"Cascadia Code","Consolas","SF Mono",ui-monospace,monospace;

  --mint-50:#f0fbf6; --mint-100:#dcf5ea; --mint-200:#b9ebd7; --mint-300:#8adcbc;
  --mint-400:#4fc79c; --mint-500:#22b183; --mint-600:#0f9a70; --mint-700:#0b7f5b; --mint-800:#0a5c45;

  --bg:#f2f8f5; --bg-wash-a:rgba(79,199,156,.20); --bg-wash-b:rgba(96,165,250,.13);
  --surface:#ffffff; --surface-2:#f6fbf8; --surface-3:#eaf5ef;
  --ink:#12241d; --text:#2b3d35; --muted:#526a5e; --dim:#5b7266;
  --line:#dcebe3; --line-2:#c3dbcf;
  --primary:#0b7f5b; --primary-hover:#0a6b4d; --primary-soft:#dcf5ea; --on-primary:#ffffff; --on-soft:#0a5c45;
  --ok:#1f9d55; --ok-soft:#e4f6ea; --ok-text:#157a3e;
  --warn:#c07c0c; --warn-soft:#fdf1dc; --warn-text:#8f5c05;
  --bad:#cf4343; --bad-soft:#fdeaea; --bad-text:#b03636;
  --info:#2f74c0; --info-soft:#e7f1fb; --info-text:#245f9e;
  --violet:#6d4ae0; --violet-soft:#efeaff; --violet-text:#5a37c4;
  --scrim:rgba(14,40,31,.42);
  --shadow-1:0 1px 2px rgba(16,44,34,.05),0 6px 18px rgba(16,44,34,.05);
  --shadow-2:0 24px 64px rgba(12,40,30,.20);
  --chart-bar:#e3efe8; --chart-on:#17a67b; --chart-today:#0b7f5b;
  --h1:#0f9a70; --h2:#2f74c0; --h3:#b9760a; --h4:#cf4343; --h5:#6d4ae0; --h6:#0e9aa7;
  --ed-bg:#ffffff; --ed-gutter:#f4faf7; --ed-text:#22332c; --ed-caret:#0b7f5b;
  --tk-c:#7d9a8c; --tk-s:#0f7b4f; --tk-k:#7c3aed; --tk-b:#c2410c;
  --tk-u:#0369a1; --tk-d:#b45309; --tk-n:#b45309; --tk-f:#0f766e;
  --bar-h:60px;
}
[data-theme="dark"]{
  color-scheme:dark;
  --bg:#0c1613; --bg-wash-a:rgba(62,207,154,.13); --bg-wash-b:rgba(96,165,250,.09);
  --surface:#122019; --surface-2:#17271f; --surface-3:#1d3128;
  --ink:#eaf6ef; --text:#d3e6db; --muted:#9db4a8; --dim:#7f978b;
  --line:#22382e; --line-2:#2e4c3d;
  --primary:#3ecf9a; --primary-hover:#5adcb0; --primary-soft:#17332a; --on-primary:#06231a; --on-soft:#8adcbc;
  --ok:#4ade80; --ok-soft:#14301f; --ok-text:#4ade80;
  --warn:#f0b429; --warn-soft:#33290f; --warn-text:#f0b429;
  --bad:#f87171; --bad-soft:#3a1c1c; --bad-text:#f87171;
  --info:#60a5fa; --info-soft:#152a3d; --info-text:#60a5fa;
  --violet:#a78bfa; --violet-soft:#241f3d; --violet-text:#a78bfa;
  --scrim:rgba(3,10,8,.66);
  --shadow-1:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.26);
  --shadow-2:0 24px 64px rgba(0,0,0,.55);
  --chart-bar:#1d3128; --chart-on:#2fa87c; --chart-today:#3ecf9a;
  --h1:#3ecf9a; --h2:#60a5fa; --h3:#f0b429; --h4:#f87171; --h5:#a78bfa; --h6:#22c3d6;
  --ed-bg:#0e1a16; --ed-gutter:#101f19; --ed-text:#d7e9df; --ed-caret:#5eead4;
  --tk-c:#6b8f80; --tk-s:#7ee0a8; --tk-k:#c4b5fd; --tk-b:#fca5a5;
  --tk-u:#7dd3fc; --tk-d:#f5b64a; --tk-n:#f5b64a; --tk-f:#5eead4;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  background:
    radial-gradient(1100px 560px at 8% -12%, var(--bg-wash-a), transparent 62%),
    radial-gradient(900px 500px at 100% -6%, var(--bg-wash-b), transparent 58%),
    var(--bg);
  background-attachment:fixed;
  color:var(--text);
  font-family:var(--font-ui);
  font-size:14px;line-height:1.55;min-height:100vh;
  -webkit-font-smoothing:antialiased;
}
button,input,select,textarea{font-family:inherit;font-size:inherit;color:inherit}
button{cursor:pointer}
h1,h2,h3{color:var(--ink)}
.hidden{display:none!important}
.ico{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.8;
  stroke-linecap:round;stroke-linejoin:round;flex:none}
.ico.fill{fill:currentColor;stroke:none}
.ico.sm{width:14px;height:14px}
:focus-visible{outline:2px solid var(--primary);outline-offset:2px;border-radius:6px}
::selection{background:var(--mint-200);color:var(--ink)}
[data-theme="dark"] ::selection{background:#2b5c48;color:#eaf6ef}

/* 滚动条：跟随主题 */
*{scrollbar-width:thin;scrollbar-color:var(--line-2) transparent}
::-webkit-scrollbar{width:11px;height:11px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:var(--line-2);border-radius:99px;border:3px solid transparent;background-clip:content-box}
::-webkit-scrollbar-thumb:hover{background:var(--mint-400);background-clip:content-box;border:3px solid transparent}
::-webkit-scrollbar-corner{background:transparent}

/* ---------------- 顶栏与导航 ---------------- */
.appbar{position:sticky;top:0;z-index:30;height:var(--bar-h);background:var(--surface);
  background:color-mix(in srgb,var(--surface) 88%,transparent);
  backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.navbar{position:sticky;top:var(--bar-h);z-index:29;background:var(--surface);
  background:color-mix(in srgb,var(--surface) 82%,transparent);
  backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.bar-in{max-width:1280px;margin:0 auto;padding:0 24px;display:flex;align-items:center;gap:14px;height:100%}
.navbar .bar-in{height:auto;min-height:46px;justify-content:space-between;gap:18px}
.brand{display:flex;align-items:center;gap:11px;min-width:0}
.logo{width:34px;height:34px;flex:none;border-radius:10px;overflow:hidden;
  box-shadow:0 3px 10px rgba(11,127,91,.28)}
.logo svg{display:block;width:100%;height:100%}
.brandtxt{min-width:0;overflow:hidden}
.brandtxt b{display:block;font-family:var(--font-display);font-size:18px;font-weight:700;
  letter-spacing:.6px;color:var(--ink);line-height:1.15;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brandtxt b i{font-style:normal;color:var(--primary);margin-left:6px;font-family:var(--font-ui);
  font-size:13px;font-weight:600;letter-spacing:1px}
.brandtxt small{display:block;color:var(--dim);font-size:11px;letter-spacing:.2px;white-space:nowrap}
.barspace{flex:1}
.bartools{display:flex;align-items:center;gap:8px;flex:none}
.chip{display:inline-flex;align-items:center;gap:6px;background:var(--primary-soft);
  border:1px solid transparent;color:var(--on-soft);border-radius:99px;padding:5px 12px;
  font-size:12px;font-weight:600;white-space:nowrap}
.chip.dim{background:var(--surface-3);color:var(--muted)}
.chip.bad{background:var(--bad-soft);color:var(--bad-text)}
.chip .ico{width:14px;height:14px}
.iconbtn{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;
  background:var(--surface);border:1px solid var(--line-2);color:var(--muted);border-radius:9px;transition:.15s}
.iconbtn:hover{color:var(--primary);border-color:var(--mint-300);background:var(--surface-2)}
.iconbtn .ico{width:17px;height:17px}
[data-theme="light"] .only-dark{display:none}
[data-theme="dark"] .only-light{display:none}

.navtabs{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;margin:0;padding:0}
.navtabs::-webkit-scrollbar{display:none}
.navtabs .tab{border:0;background:transparent;border-bottom:2px solid transparent;border-radius:0;
  padding:12px 14px;color:var(--muted);font-weight:600;font-size:13px;white-space:nowrap;transition:.15s}
.navtabs .tab:hover{color:var(--ink);background:var(--surface-3)}
.navtabs .tab.on{color:var(--primary);border-bottom-color:var(--primary)}
.hero{display:flex;gap:9px;align-items:center;flex-wrap:wrap;justify-content:flex-end;padding:6px 0}
.lv{display:inline-flex;align-items:center;gap:5px;background:var(--primary);color:var(--on-primary);
  border-radius:99px;padding:4px 12px;font-family:var(--font-display);font-size:12.5px;font-weight:700;letter-spacing:.5px}
.xpwrap{display:flex;align-items:center;gap:7px}
.xpbar{width:104px;height:7px;background:var(--surface-3);border-radius:99px;overflow:hidden;
  box-shadow:inset 0 0 0 1px var(--line)}
.xpbar i{display:block;height:100%;background:linear-gradient(90deg,var(--mint-500),var(--mint-300));
  border-radius:99px;transition:width .5s ease}
.xptext{font-size:11.5px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}

/* ---------------- 布局 ---------------- */
.wrap{max-width:1280px;margin:0 auto;padding:20px 24px 72px}
.main{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(320px,1fr);gap:16px;align-items:start}
.left{display:flex;flex-direction:column;gap:16px;min-width:0}
.side{display:flex;flex-direction:column;gap:16px;min-width:0}
@media (min-width:1081px){.side{position:sticky;top:calc(var(--bar-h) + 58px)}}
.reportgrid{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:16px;align-items:start}
.reportwide{grid-column:1/-1}
@media (max-width:1080px){.reportgrid{grid-template-columns:1fr}}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow-1);
  scroll-margin-top:120px;animation:rise .28s ease both}
.pad{padding:16px 18px}
@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.sect-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px;flex-wrap:wrap}
.sect-head h2{font-size:14px;margin:0;font-weight:700;letter-spacing:.3px;display:flex;align-items:center;gap:8px}
.sect-head h2 .ico{color:var(--primary)}
.sect-head .hint{color:var(--dim);font-size:11.5px}
.headtools{display:flex;align-items:center;gap:8px;flex-wrap:wrap}

/* 统计卡 */
.statgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.stat{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:13px 15px;
  box-shadow:var(--shadow-1);display:flex;gap:11px;align-items:center;animation:rise .28s ease both}
.stat .si{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;flex:none}
.stat .si .ico{width:17px;height:17px}
.stat.s1 .si{background:var(--primary-soft);color:var(--on-soft)}
.stat.s2 .si{background:var(--info-soft);color:var(--info)}
.stat.s3 .si{background:var(--warn-soft);color:var(--warn)}
.stat.s4 .si{background:var(--violet-soft);color:var(--violet)}
.stat .sv{display:block;min-width:0}
.stat b{display:block;font-family:var(--font-display);font-size:23px;font-weight:700;line-height:1.1;
  color:var(--ink);font-variant-numeric:tabular-nums;letter-spacing:.3px}
.stat .sl{display:block;color:var(--dim);font-size:11.5px;margin-top:3px}

/* 进度 */
.pbar{height:9px;background:var(--surface-3);border-radius:99px;overflow:hidden;box-shadow:inset 0 0 0 1px var(--line)}
.pbar i{display:block;height:100%;background:linear-gradient(90deg,var(--mint-600),var(--mint-400));
  border-radius:99px;transition:width .55s cubic-bezier(.22,.7,.3,1)}
.pmeta{display:flex;justify-content:space-between;gap:12px;color:var(--dim);font-size:11.5px;margin-top:9px;flex-wrap:wrap}
.pmeta b{color:var(--primary);font-weight:700;font-variant-numeric:tabular-nums}

/* 今日列表 */
.items{display:flex;flex-direction:column;gap:6px}
.item{display:grid;grid-template-columns:58px 12px minmax(0,1fr) auto;gap:11px;align-items:center;
  padding:10px 12px;border-radius:11px;border:1px solid transparent;background:var(--surface-2);
  cursor:pointer;transition:background .15s,border-color .15s,transform .15s}
.item:hover{background:var(--surface-3);border-color:var(--line-2)}
.item.sel{background:var(--primary-soft);border-color:var(--mint-300);box-shadow:inset 3px 0 0 var(--primary)}
.item.done{opacity:.72}
.item.expired{opacity:.5}
.time{font-variant-numeric:tabular-nums;color:var(--muted);font-size:12px;line-height:1.35;font-family:var(--font-display)}
.time span{display:block;color:var(--dim);font-size:10.5px}
.dot{width:9px;height:9px;border-radius:99px;background:var(--line-2);justify-self:center}
.dot.done{background:var(--ok)}
.dot.doing{background:var(--primary);box-shadow:0 0 0 4px var(--primary-soft)}
.dot.unfinished{background:var(--bad)}
.ititle{font-size:13.5px;font-weight:600;color:var(--ink);display:flex;align-items:baseline;gap:7px;min-width:0}
.ititle em{font-style:normal;color:var(--dim);font-size:11px;font-weight:400;font-family:var(--font-display);flex:none}
.ititle span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.isub{color:var(--dim);font-size:11px;margin-top:4px;display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.tag{border-radius:5px;padding:1px 6px;font-size:10.5px;font-weight:600;background:var(--surface-3);color:var(--muted)}
.tag.new{background:var(--primary-soft);color:var(--on-soft)}
.tag.review{background:var(--info-soft);color:var(--info-text)}
.diff{font-weight:600}
.diff.easy{color:var(--ok-text)} .diff.mid{color:var(--warn-text)} .diff.hard{color:var(--bad-text)}
.pill{display:inline-flex;align-items:center;gap:5px;border-radius:99px;padding:3px 10px;font-size:10.5px;
  font-weight:600;white-space:nowrap;border:1px solid transparent}
.pill.muted{color:var(--muted);background:var(--surface-3)}
.pill.live{color:var(--on-soft);background:var(--primary-soft);border-color:var(--mint-300)}
.pill.ok{color:var(--ok-text);background:var(--ok-soft)}
.pill.warn{color:var(--warn-text);background:var(--warn-soft)}
.pill.bad{color:var(--bad-text);background:var(--bad-soft)}
.pill.info{color:var(--info-text);background:var(--info-soft)}

/* 专注卡 */
.timer{padding:18px}
.kicker{display:inline-flex;align-items:center;gap:6px;color:var(--primary);font-size:10.5px;
  letter-spacing:1.6px;font-weight:700;text-transform:uppercase}
.timer h2{font-size:19px;margin:8px 0 4px;line-height:1.35;font-weight:700}
.timer .meta{color:var(--dim);font-size:11.5px}
.thead{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.clock{display:flex;align-items:baseline;gap:9px;margin:18px 0 9px;font-variant-numeric:tabular-nums}
.clock b{font-family:var(--font-display);font-size:44px;letter-spacing:1px;font-weight:700;line-height:1;color:var(--ink)}
.clock span{color:var(--dim);font-size:12px}
.clock.over b{color:var(--bad)}
.tbar{height:8px;background:var(--surface-3);border-radius:99px;overflow:hidden;box-shadow:inset 0 0 0 1px var(--line)}
.tbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--mint-600),var(--mint-400));
  border-radius:99px;transition:width .6s ease}
.tbar.over i{background:linear-gradient(90deg,var(--bad),#f08a8a)}
.extras{display:flex;gap:6px;flex-wrap:wrap;margin-top:13px}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:15px}
.reslist{display:flex;gap:4px;flex-wrap:wrap;margin-top:11px;padding-top:11px;border-top:1px dashed var(--line)}
.tip{color:var(--muted);font-size:12px;line-height:1.75}
.donebox{margin-top:14px;background:var(--ok-soft);border:1px solid transparent;border-radius:11px;
  padding:11px 13px;font-size:12.5px;color:var(--text);line-height:1.75}
.donebox b{color:var(--ok-text)}
.donebox.bad{background:var(--bad-soft)} .donebox.bad b{color:var(--bad-text)}
.legend{display:flex;flex-direction:column;gap:9px;margin-top:12px}
.lg{display:grid;grid-template-columns:10px minmax(0,1fr);gap:9px;align-items:start;font-size:12px}
.lg i{width:9px;height:9px;border-radius:99px;margin-top:5px}
.lg b{display:block;color:var(--ink);font-weight:600;font-size:12px}
.lg span{color:var(--dim);font-size:11px;display:block;margin-top:1px}
.lg.ok i{background:var(--ok)} .lg.warn i{background:var(--warn)}
.lg.info i{background:var(--info)} .lg.bad i{background:var(--bad)}

/* 按钮 */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:34px;padding:0 14px;
  border:1px solid var(--line-2);background:var(--surface);color:var(--text);border-radius:9px;
  font-size:12.5px;font-weight:600;transition:.15s;white-space:nowrap}
.btn:hover{background:var(--surface-2);border-color:var(--mint-300);color:var(--ink)}
.btn:active{transform:translateY(1px)}
.btn.primary{background:var(--primary);border-color:var(--primary);color:var(--on-primary);
  box-shadow:0 2px 8px rgba(11,127,91,.24)}
.btn.primary:hover{background:var(--primary-hover);border-color:var(--primary-hover);color:var(--on-primary)}
.btn.soft{background:var(--primary-soft);border-color:transparent;color:var(--on-soft)}
.btn.soft:hover{background:var(--mint-200);color:var(--on-soft)}
[data-theme="dark"] .btn.soft:hover{background:#1e4234}
.btn.ghost{background:transparent;border-color:transparent;color:var(--muted)}
.btn.ghost:hover{background:var(--surface-3);color:var(--ink);border-color:transparent}
.btn.danger{background:var(--bad-soft);border-color:transparent;color:var(--bad-text)}
.btn.danger:hover{background:var(--bad);color:#fff}
.btn.lg{height:40px;padding:0 18px;font-size:13.5px;border-radius:10px}
.btn.sm{height:28px;padding:0 10px;font-size:11.5px;border-radius:8px}
.btn:disabled{opacity:.45;cursor:not-allowed;transform:none}
.btn kbd{background:rgba(0,0,0,.08);border-radius:4px;padding:1px 5px;font-size:10px;
  font-family:var(--font-ui);font-weight:600;margin-left:2px}
.btn.primary kbd{background:rgba(0,0,0,.18)}

/* 最近记录 */
.rrow{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid var(--line);font-size:12.5px}
.rrow:last-child{border-bottom:0}
.rrow .t{color:var(--ink);font-weight:600}
.rrow .m{color:var(--dim);font-size:11.5px;white-space:nowrap;display:flex;align-items:center;gap:7px}
.rrow.click{cursor:pointer;border-radius:8px;padding:9px 8px;margin:0 -8px;border-bottom:1px solid var(--line)}
.rrow.click:hover{background:var(--surface-2)}
.empty{color:var(--dim);font-size:12.5px;padding:16px 2px;line-height:1.85}
footer{margin-top:26px;color:var(--dim);font-size:11px;line-height:1.8;text-align:center}

/* 分段控件 */
.tabs{display:inline-flex;gap:3px;background:var(--surface-3);border:1px solid var(--line);border-radius:10px;padding:3px}
.tabs .tab{border:0;background:transparent;color:var(--muted);border-radius:7px;padding:6px 12px;
  font-size:12px;font-weight:600;transition:.15s;white-space:nowrap}
.tabs .tab:hover{color:var(--ink)}
.tabs .tab.on{background:var(--surface);color:var(--primary);box-shadow:var(--shadow-1)}

/* 专题 */
.topicgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(268px,1fr));gap:12px}
.topiccard{background:var(--surface-2);border:1px solid var(--line);border-radius:12px;overflow:hidden;transition:.15s}
.topiccard:hover{border-color:var(--mint-300)}
.topiccard.open{background:var(--surface);border-color:var(--mint-300);box-shadow:var(--shadow-1)}
.thead-btn{display:flex;width:100%;justify-content:space-between;align-items:center;gap:10px;
  background:transparent;border:0;padding:13px 14px;text-align:left}
.thead-btn b{font-size:13.5px;color:var(--ink)}
.thead-btn .chev{color:var(--dim);transition:transform .2s}
.topiccard.open .chev{transform:rotate(90deg)}
.tprog{height:4px;background:var(--surface-3);margin:0 14px}
.tprog i{display:block;height:100%;background:var(--mint-400)}
.topicproblems{display:none;padding:10px 12px 12px}
.topiccard.open .topicproblems{display:block}
.tprobs{display:flex;flex-direction:column;gap:5px}
.tprob{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 9px;
  border-radius:8px;background:var(--surface-2);font-size:12.5px;border:1px solid var(--line)}
.tprob .tt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--text)}
.tprob .tbtn{display:flex;gap:5px;flex:none}
.mini{display:inline-flex;align-items:center;gap:4px;background:var(--surface);border:1px solid var(--line-2);
  color:var(--muted);border-radius:7px;padding:3px 9px;font-size:11px;font-weight:600;transition:.15s}
.mini:hover{border-color:var(--mint-300);color:var(--primary);background:var(--primary-soft)}
.tprob.done .tt{color:var(--dim);text-decoration:line-through}

/* 徽章 */
.badgegrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(154px,1fr));gap:12px}
.badge{background:var(--surface-2);border:1px solid var(--line);border-radius:12px;padding:15px 12px;text-align:center}
.badge .bico{font-size:26px;line-height:1}
.badge b{display:block;font-size:13px;margin-top:8px;color:var(--ink)}
.badge span{display:block;color:var(--dim);font-size:11px;margin-top:4px;line-height:1.55}
.badge .pill{margin-top:9px}
.badge.off{opacity:.5;filter:grayscale(.65)}
.badge.on{border-color:var(--mint-300);background:var(--primary-soft)}

/* 图表 */
.chart{width:100%;height:auto;max-width:720px;display:block}
.chart .bar{fill:var(--chart-bar)}
.chart .bar.on{fill:var(--chart-on)}
.chart .bar.today{fill:var(--chart-today)}
.chart .val{fill:var(--muted);font-family:var(--font-display);font-size:11px;font-weight:700;text-anchor:middle}
.chart .day{fill:var(--muted);font-family:var(--font-ui);font-size:10.5px;text-anchor:middle}
.chart .cnt{fill:var(--dim);font-family:var(--font-ui);font-size:9.5px;text-anchor:middle}
.chart .base{stroke:var(--line-2);stroke-width:1}
.chart .goal{stroke:var(--warn);stroke-width:1.4;stroke-dasharray:5 4}
.chart .goaltx{fill:var(--warn);font-family:var(--font-ui);font-size:10px;font-weight:600}
.finger{display:grid;grid-template-columns:132px minmax(0,1fr) 42px;gap:11px;align-items:center;margin:9px 0}
.finger .fl{font-size:12.5px;color:var(--text)}
.finger .pbar i{background:var(--fc,var(--mint-500))}
.finger .fn{font-family:var(--font-display);font-size:12.5px;color:var(--muted);text-align:right;font-variant-numeric:tabular-nums}

/* 弹层 */
.overlay{position:fixed;inset:0;background:var(--scrim);backdrop-filter:blur(4px);
  display:flex;align-items:flex-start;justify-content:center;padding:6vh 18px 40px;z-index:50;overflow:auto}
.overlay.top{z-index:60}
.modal{width:min(720px,100%);background:var(--surface);border:1px solid var(--line);border-radius:16px;
  box-shadow:var(--shadow-2);animation:pop .2s cubic-bezier(.22,.7,.3,1);max-height:88vh;display:flex;flex-direction:column}
.modal.wide{width:min(960px,100%)}
.modal.confirm{width:min(440px,100%)}
@keyframes pop{from{transform:translateY(10px) scale(.99);opacity:.4}to{transform:none;opacity:1}}
.mhead{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:15px 20px;border-bottom:1px solid var(--line);flex:none}
.mhead h3{margin:0;font-size:15px;font-weight:700}
.mclose{display:grid;place-items:center;width:30px;height:30px;background:transparent;border:0;
  color:var(--dim);border-radius:8px;flex:none}
.mclose:hover{color:var(--bad);background:var(--bad-soft)}
.mbody{padding:18px 20px 20px;overflow:auto}
.mfoot{display:flex;justify-content:flex-end;gap:9px;margin-top:18px;flex-wrap:wrap}
.mfoot.stickyfoot{position:sticky;bottom:-20px;background:var(--surface);padding:14px 0 20px;
  margin-bottom:-20px;border-top:1px solid var(--line);box-shadow:0 -8px 16px rgba(16,44,34,.05)}
.confirmtext{color:var(--muted);font-size:13px;line-height:1.8;margin:0}

/* 富文本 */
.md{line-height:1.85;font-size:13.5px;color:var(--text)}
.md h1{font-size:20px;margin:0 0 12px}
.md h2{font-size:14px;color:var(--primary);margin:22px 0 8px;letter-spacing:.3px}
.md h3{font-size:13.5px;margin:16px 0 6px}
.md p{margin:8px 0}
.md ul,.md ol{margin:8px 0;padding-left:22px}
.md li{margin:4px 0}
.md code{background:var(--primary-soft);border-radius:5px;padding:1px 6px;
  font-family:var(--font-mono);font-size:12px;color:var(--on-soft)}
.md pre{background:var(--surface-2);border:1px solid var(--line);border-radius:10px;padding:12px 14px;
  overflow:auto;font-size:12.5px;line-height:1.65}
.md pre code{background:none;padding:0;color:var(--text);font-size:12.5px}
.md a{color:var(--primary);text-underline-offset:2px}
.md table{border-collapse:collapse;width:100%;margin:10px 0;font-size:12.5px}
.md th,.md td{border:1px solid var(--line);padding:7px 10px;text-align:left}
.md th{background:var(--surface-2);color:var(--ink)}
.md blockquote{margin:10px 0;padding:8px 14px;border-left:3px solid var(--mint-300);
  background:var(--surface-2);border-radius:0 8px 8px 0;color:var(--muted)}
.code{background:var(--surface-2);border:1px solid var(--line);border-radius:10px;padding:13px 15px;
  overflow:auto;font-family:var(--font-mono);font-size:12.3px;line-height:1.65;
  color:var(--text);max-height:52vh;white-space:pre;margin:0}
.gate{background:var(--warn-soft);border:1px solid transparent;color:var(--text);
  border-radius:11px;padding:12px 14px;font-size:12.5px;line-height:1.8;margin-bottom:14px}
.gate b{color:var(--warn-text)}
.hintbox{background:var(--warn-soft);border-left:3px solid var(--warn);
  border-radius:10px;padding:13px 15px;font-size:13.5px;line-height:1.85;color:var(--text)}
.hintbox b{color:var(--warn-text)}
.caseintro{color:var(--muted);font-size:12px;line-height:1.75;margin:2px 0 12px;
  background:var(--info-soft);border-radius:10px;padding:10px 13px}
.caseintro b{color:var(--info-text)}
.opt{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0}
@media (max-width:560px){.opt{grid-template-columns:1fr}}
.opt label{border:1px solid var(--line-2);border-radius:11px;padding:11px 13px;cursor:pointer;
  background:var(--surface-2);font-size:12.5px;font-weight:600;color:var(--ink);transition:.15s;display:block}
.opt label:hover{border-color:var(--mint-300)}
.opt label:has(input:checked){border-color:var(--primary);background:var(--primary-soft);box-shadow:inset 0 0 0 1px var(--primary)}
.opt input{margin-right:7px;accent-color:var(--primary)}
.opt small{display:block;color:var(--muted);font-size:11px;margin-top:4px;line-height:1.55;font-weight:400}
.field{margin:12px 0}
.field label{display:block;color:var(--muted);font-size:11.5px;font-weight:600;margin-bottom:6px}
.field input,.field textarea,.field select{width:100%;background:var(--surface-2);border:1px solid var(--line-2);
  color:var(--ink);border-radius:9px;padding:9px 12px;font-size:12.5px;outline:none;transition:.15s}
.field textarea{line-height:1.7;resize:vertical;font-family:var(--font-ui)}
.field input:focus,.field textarea:focus,.field select:focus{border-color:var(--primary);
  background:var(--surface);box-shadow:0 0 0 3px var(--primary-soft)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.check{display:flex;align-items:flex-start;gap:9px;font-size:12.5px;color:var(--muted);margin:10px 0;line-height:1.6;cursor:pointer}
.check input{accent-color:var(--primary);margin-top:3px;flex:none;width:15px;height:15px}
.subhead{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:20px 0 4px;
  padding-top:16px;border-top:1px solid var(--line)}
.subhead h2{font-size:13.5px;margin:0}
.subhead span{color:var(--dim);font-size:11.5px}

/* 判题结果 */
.res{border:1px solid var(--line);border-radius:10px;padding:10px 13px;margin:8px 0;font-size:12px}
.res.ok{border-color:transparent;background:var(--ok-soft)}
.res.bad{border-color:transparent;background:var(--bad-soft)}
.reshead{display:flex;justify-content:space-between;gap:10px;align-items:center}
.res pre{white-space:pre-wrap;color:var(--muted);font-size:11px;margin:6px 0 0;max-height:160px;overflow:auto;font-family:var(--font-mono)}
.metrics{display:flex;gap:15px;align-items:center;padding:12px 14px;margin-bottom:12px;
  background:var(--surface-2);border:1px solid var(--line);border-radius:12px}
.ringbox{flex:none}
.ringbox circle{fill:none;stroke-width:8}
.ring-bg{stroke:var(--surface-3)}
.ring-fg{stroke:var(--primary);stroke-linecap:round;transition:stroke-dasharray .55s ease}
.ringbox.ok .ring-fg{stroke:var(--ok)} .ringbox.warn .ring-fg{stroke:var(--warn)} .ringbox.bad .ring-fg{stroke:var(--bad)}
.ring-val{fill:var(--ink);font-family:var(--font-display);font-size:17px;font-weight:700;text-anchor:middle}
.ring-lab{fill:var(--dim);font-family:var(--font-ui);font-size:9px;text-anchor:middle}
.mgrid{flex:1;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;min-width:0}
.mcell{background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:8px 9px;text-align:center}
.mcell b{display:block;font-family:var(--font-display);font-size:17px;font-variant-numeric:tabular-nums;color:var(--ink)}
.mcell span{color:var(--dim);font-size:10px}
.mcell.ok b{color:var(--ok-text)} .mcell.warn b{color:var(--warn-text)} .mcell.bad b{color:var(--bad-text)}
.mcell.wide{grid-column:1/-1;display:flex;align-items:baseline;justify-content:center;gap:8px;flex-wrap:wrap;row-gap:2px}
.mcell.wide b{font-size:13px;color:var(--text)}
.caselist{flex:1;overflow:auto;min-height:0;padding-right:3px}
.case{border:1px solid var(--line);border-radius:10px;margin:8px 0;background:var(--surface-2);overflow:hidden}
.case.good{border-color:var(--mint-300)}
.case.bad{border-color:var(--bad)}
.casehead{display:flex;width:100%;justify-content:space-between;align-items:center;gap:10px;
  padding:10px 12px;cursor:pointer;font-size:12px;font-weight:600;color:var(--text);
  background:transparent;border:0;text-align:left}
.casehead:hover{background:var(--surface-3)}
.casehead .pill{margin-left:8px}
.casehead .chev{color:var(--dim);transition:transform .2s}
.case.open .casehead .chev{transform:rotate(90deg)}
.casems{color:var(--dim);font-size:11px;font-variant-numeric:tabular-nums;font-family:var(--font-display);
  display:flex;align-items:center;gap:8px;flex:none}
.casebody{display:none;padding:2px 12px 12px}
.case.open .casebody{display:block}
.io{margin:8px 0}
.io label{display:block;font-size:10px;color:var(--dim);letter-spacing:1.2px;margin-bottom:5px;font-weight:600}
.io pre{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:9px 11px;
  font-family:var(--font-mono);font-size:11.5px;line-height:1.6;color:var(--text);
  max-height:170px;overflow:auto;white-space:pre-wrap;word-break:break-all}
.casedetail{margin:8px 0 0;background:var(--bad-soft);border-radius:8px;padding:9px 11px;
  font-size:11.5px;line-height:1.7;color:var(--bad);white-space:pre-wrap;word-break:break-all;
  max-height:180px;overflow:auto;font-family:var(--font-mono)}
.casenote{margin:8px 0 0;color:var(--warn-text);font-size:11px;line-height:1.65}

/* ---------------- 写代码工作台 ---------------- */
.ws{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;
  background:
    radial-gradient(1000px 520px at 8% -12%, var(--bg-wash-a), transparent 60%),
    radial-gradient(820px 460px at 102% -4%, var(--bg-wash-b), transparent 55%),
    var(--bg)}
.wshead{display:flex;align-items:center;gap:14px;padding:10px 18px;flex-wrap:wrap;
  border-bottom:1px solid var(--line);background:var(--surface);
  background:color-mix(in srgb,var(--surface) 90%,transparent);
  backdrop-filter:blur(12px)}
.wsleft{display:flex;align-items:center;gap:11px;min-width:0}
.wstitle{display:flex;align-items:center;gap:9px;min-width:0}
.wstitle b{font-size:14.5px;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:34vw}
.wsmodes{display:inline-flex;gap:3px;background:var(--surface-3);border:1px solid var(--line);border-radius:10px;padding:3px;flex:none}
.wsmodes button{background:transparent;border:0;color:var(--muted);padding:7px 15px;font-size:12.5px;
  font-weight:600;border-radius:7px;transition:.15s}
.wsmodes button:hover{color:var(--ink)}
.wsmodes button.on{background:var(--surface);color:var(--primary);box-shadow:var(--shadow-1)}
.wsright{display:flex;align-items:center;gap:8px;margin-left:auto;flex-wrap:wrap}
.pcchip{display:inline-flex;align-items:center;gap:7px;font-size:11.5px;font-weight:600;color:var(--muted);
  border:1px solid var(--line);border-radius:99px;padding:5px 12px;background:var(--surface-2);white-space:nowrap}
.pcchip i{width:7px;height:7px;border-radius:99px;background:var(--line-2);flex:none}
.pcchip.ok{color:var(--ok-text);border-color:transparent;background:var(--ok-soft)}
.pcchip.ok i{background:var(--ok)}
.pcchip.err{color:var(--bad-text);border-color:transparent;background:var(--bad-soft);cursor:pointer}
.pcchip.err i{background:var(--bad)}
.pcchip.busy i{background:var(--warn);animation:pcp 1s ease infinite}
@keyframes pcp{50%{opacity:.3}}
.wsbody{flex:1;display:grid;grid-template-columns:var(--ws-left,58%) 12px minmax(0,1fr);
  gap:0;padding:14px 16px;min-height:0}
.wspanel{background:var(--surface);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow-1);
  display:flex;flex-direction:column;min-height:0;min-width:0;overflow:hidden}
.split{display:grid;place-items:center;cursor:col-resize;border:0;background:transparent;padding:0;touch-action:none}
.split::before{content:"";width:3px;height:48px;border-radius:99px;background:var(--line-2);transition:.15s}
.split:hover::before,.split:focus-visible::before{background:var(--primary);height:64px}
body.resizing{cursor:col-resize;user-select:none}
.edtop{display:flex;justify-content:space-between;gap:10px;padding:9px 14px;
  border-bottom:1px solid var(--line);font-size:11px;color:var(--dim);flex-wrap:wrap;background:var(--surface-2)}
.edtop span:first-child{font-family:var(--font-mono);color:var(--muted)}
.edwrap{flex:1;display:flex;min-height:0;background:var(--ed-bg)}
.gutter{width:54px;flex:none;background:var(--ed-gutter);border-right:1px solid var(--line);user-select:none}
.gutter > div{height:100%;overflow:hidden;padding:12px 0;color:var(--dim);
  font-family:var(--font-mono);font-size:12px;line-height:21px;text-align:right}
.gutter div div{height:21px;padding-right:11px}
.gutter div div.err{color:var(--bad);background:var(--bad-soft);font-weight:700}
.edmain{position:relative;flex:1;min-width:0}
.edhl,.edmain textarea{position:absolute;inset:0;margin:0;border:0;padding:12px 14px;
  font-family:var(--font-mono);font-size:13px;line-height:21px;
  tab-size:4;white-space:pre;overflow:auto}
.edhl{pointer-events:none;color:var(--ed-text);overflow:hidden;z-index:1}
.edmain textarea{background:transparent;color:transparent;caret-color:var(--ed-caret);resize:none;
  outline:none;z-index:2;overflow:auto}
.edmain textarea::selection{background:var(--mint-200)}
[data-theme="dark"] .edmain textarea::selection{background:#2b5c48}
.tk-c{color:var(--tk-c);font-style:italic}
.tk-s{color:var(--tk-s)} .tk-k{color:var(--tk-k)} .tk-b{color:var(--tk-b)}
.tk-u{color:var(--tk-u)} .tk-d{color:var(--tk-d)} .tk-n{color:var(--tk-n)} .tk-f{color:var(--tk-f)}
.edstatus{display:flex;justify-content:space-between;gap:10px;padding:7px 14px;
  border-top:1px solid var(--line);font-size:11px;color:var(--dim);font-variant-numeric:tabular-nums;background:var(--surface-2)}
.respanel{padding:14px 15px}
.reshead2{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}
.reshead2 h3{margin:0;font-size:13.5px}
.codestate{color:var(--dim);font-size:11.5px}
.codehint{color:var(--muted);font-size:11.5px;line-height:1.7;margin:2px 0 8px}
.coachbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px}
.editor{width:100%;height:46vh;min-height:280px;background:var(--ed-bg);color:var(--ed-text);
  border:0;border-radius:0;padding:13px 15px;outline:none;resize:vertical;
  font-family:var(--font-mono);font-size:13px;line-height:1.65;
  tab-size:4;white-space:pre;overflow:auto;caret-color:var(--ed-caret)}
.editor:focus{box-shadow:inset 0 0 0 2px var(--primary-soft)}

/* 考试 / 面试 */
.examconfig{padding:4vh 16px;flex:1;overflow:auto}
.setupcard{max-width:540px;margin:5vh auto}
.setupcard.wide{max-width:780px}
.exambody{flex:1;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:14px;padding:14px 16px;min-height:0}
.examleft{display:flex;flex-direction:column;min-height:0;gap:10px}
.examtabbar{display:flex;gap:6px;flex-wrap:wrap}
.examtab{border:1px solid var(--line-2);background:var(--surface);color:var(--muted);border-radius:9px;
  padding:7px 13px;font-size:12px;font-weight:600;transition:.15s}
.examtab:hover{border-color:var(--mint-300);color:var(--ink)}
.examtab.on{border-color:var(--primary);color:var(--on-primary);background:var(--primary)}
.examstmt{flex:1;overflow:auto;background:var(--surface);border:1px solid var(--line);border-radius:14px;
  padding:16px 18px;box-shadow:var(--shadow-1)}
.examstmt .caseintro pre{background:var(--surface);border:1px solid var(--line);border-radius:8px;
  padding:8px 10px;font-family:var(--font-mono);font-size:11.5px;margin:6px 0 0;white-space:pre-wrap;color:var(--text)}
.examright{display:flex;flex-direction:column;min-height:0;background:var(--surface);border:1px solid var(--line);
  border-radius:14px;overflow:hidden;box-shadow:var(--shadow-1)}
.examactions{display:flex;gap:10px;align-items:center;padding:10px 13px;border-top:1px solid var(--line);background:var(--surface-2)}
.clockchip{font-family:var(--font-display);font-variant-numeric:tabular-nums;font-size:14px;font-weight:700;letter-spacing:.5px}
.clockchip.low{background:var(--bad-soft);color:var(--bad-text)}

/* 提示条 */
.toastwrap{position:fixed;left:50%;bottom:26px;transform:translateX(-50%);z-index:99;
  display:flex;flex-direction:column-reverse;gap:8px;align-items:center;pointer-events:none;max-width:min(92vw,560px)}
.toast{display:flex;align-items:center;gap:9px;background:var(--surface);border:1px solid var(--line-2);
  border-left:3px solid var(--primary);color:var(--text);padding:11px 16px;border-radius:11px;
  font-size:12.5px;font-weight:500;box-shadow:var(--shadow-2);opacity:0;transform:translateY(10px);
  transition:opacity .2s,transform .2s;max-width:100%}
.toast.show{opacity:1;transform:none}
.toast.bad{border-left-color:var(--bad)}
.toast.warn{border-left-color:var(--warn)}
.toast .ico{color:var(--primary)}
.toast.bad .ico{color:var(--bad)} .toast.warn .ico{color:var(--warn)}
.spin{display:inline-block;width:13px;height:13px;border:2px solid var(--line-2);
  border-top-color:var(--primary);border-radius:50%;animation:sp .7s linear infinite;vertical-align:-2px;margin-right:7px;flex:none}
@keyframes sp{to{transform:rotate(360deg)}}
.warnbox{background:var(--warn-soft);border:1px solid transparent;color:var(--text);
  border-radius:12px;padding:12px 15px;font-size:12.5px;line-height:1.8;margin-bottom:16px;
  display:flex;gap:10px;align-items:flex-start}
.warnbox .ico{color:var(--warn);margin-top:2px}
.warnbox b{color:var(--warn-text)}

/* ---------------- 响应式 ---------------- */
@media (max-width:1080px){
  .main{grid-template-columns:1fr}
  .side{order:-1}
  .statgrid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:920px){
  .wsbody{grid-template-columns:1fr;grid-template-rows:minmax(320px,50vh) minmax(300px,1fr);overflow:auto;gap:12px}
  .split{display:none}
  .exambody{grid-template-columns:1fr;overflow:auto}
  .examstmt{max-height:42vh}
  .wshead{padding:9px 12px;gap:9px}
  .wstitle b{max-width:42vw;font-size:13.5px}
  .wsmodes button{padding:6px 11px;font-size:12px}
  .wsright{margin-left:0;gap:6px}
  .wsright .btn kbd{display:none}
  .mgrid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .metrics{gap:11px;padding:10px 11px}
}
@media (max-width:700px){
  :root{--bar-h:54px}
  .bar-in{padding:0 14px;gap:9px}
  .wrap{padding:16px 14px 64px}
  .brandtxt small{display:none}
  .brandtxt b{font-size:16px}
  .brandtxt b i{display:none}
  #deadlineChip{display:none}
  #dateChip{font-size:11px;padding:4px 9px}
  .logo{width:30px;height:30px}
  .navbar .bar-in{flex-direction:column;align-items:stretch;gap:0;padding-bottom:6px}
  .hero{justify-content:flex-start;padding:2px 0 4px}
  .xpbar{width:76px}
  .statgrid{gap:9px}
  .stat{padding:11px 12px;gap:9px}
  .stat b{font-size:20px}
  .grid2{grid-template-columns:1fr}
  .item{grid-template-columns:50px 10px minmax(0,1fr);row-gap:6px}
  .item .istatus{grid-column:3;justify-self:start}
  .finger{grid-template-columns:104px minmax(0,1fr) 36px}
  .clock b{font-size:36px}
  .modal{max-height:92vh}
  .overlay{padding:3vh 12px 24px}
  .wshead{gap:8px;padding:8px 10px}
  .wsright{width:100%;margin-left:0;gap:6px}
  .wsright .btn{height:32px;padding:0 10px;font-size:12px}
  #wsReset{width:32px;padding:0}
  #wsReset .btnlabel{display:none}
  .pcchip{font-size:10.5px;padding:4px 9px}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important}
}
</style>
</head>
<body>
<header class="appbar">
  <div class="bar-in">
    <div class="brand">
      <span class="logo" aria-hidden="true">
        <svg viewBox="0 0 32 32">
          <defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stop-color="#63dcae"/><stop offset="1" stop-color="#0b7f5b"/>
          </linearGradient></defs>
          <rect width="32" height="32" rx="9" fill="url(#lg)"/>
          <path d="M9 16.6l4.7 4.7L23.2 11.8" fill="none" stroke="#fff" stroke-width="2.7"
            stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </span>
      <span class="brandtxt">
        <b>HOT 100<i>训练台</i></b>
        <small>ACM / 核心代码 · Python · 25 分钟一题</small>
      </span>
    </div>
    <div class="barspace"></div>
    <div class="bartools">
      <span class="chip" id="dateChip">--</span>
      <span class="chip dim" id="deadlineChip">截止 --</span>
      <button class="iconbtn" id="btnTheme" aria-label="切换深色模式" title="切换深色 / 浅色">
        <span class="only-light" data-icon="moon"></span><span class="only-dark" data-icon="sun"></span>
      </button>
      <button class="btn ghost" id="btnSettings"><span data-icon="gear"></span>设置</button>
    </div>
  </div>
</header>

<nav class="navbar" aria-label="主导航">
  <div class="bar-in">
    <div class="navtabs" id="navTabs" role="tablist">
      <button class="tab on" data-view="practice" role="tab" aria-selected="true">练习计划</button>
      <button class="tab" data-view="topic" role="tab" aria-selected="false">专题练习</button>
      <button class="tab" data-view="exam" role="tab" aria-selected="false">模拟考试</button>
      <button class="tab" data-view="interview" role="tab" aria-selected="false">手撕面试</button>
      <button class="tab" data-view="report" role="tab" aria-selected="false">复盘报告</button>
    </div>
    <div class="hero">
      <span class="lv" id="heroLv">Lv1</span>
      <span class="xpwrap">
        <span class="xpbar" title="等级经验"><i id="heroXpBar" style="width:0%"></i></span>
        <span class="xptext" id="heroXp">0 XP</span>
      </span>
      <span class="chip dim" id="heroStreak"><span data-icon="flame"></span>0 天</span>
      <button class="btn soft sm" id="btnBadges"><span data-icon="medal"></span>徽章 <span id="heroBadgeCount">0</span></button>
    </div>
  </div>
</nav>

<div class="wrap">
  <div class="warnbox hidden" id="warnBox"></div>

  <div class="main" id="viewPractice">
    <section class="left">
      <div class="statgrid">
        <div class="stat s1"><span class="si" data-icon="target"></span><span class="sv"><b id="statDone">0</b><span class="sl">已完成 / 总题数</span></span></div>
        <div class="stat s2"><span class="si" data-icon="check"></span><span class="sv"><b id="statToday">0</b><span class="sl">今日完成</span></span></div>
        <div class="stat s3"><span class="si" data-icon="clock"></span><span class="sv"><b id="statMinutes">0</b><span class="sl">今日分钟</span></span></div>
        <div class="stat s4"><span class="si" data-icon="layers"></span><span class="sv"><b id="statLeft">0</b><span class="sl">剩余题数</span></span></div>
      </div>

      <div class="panel pad">
        <div class="pbar"><i id="globalBar" style="width:0%"></i></div>
        <div class="pmeta"><span id="progressText">--</span><span id="paceText">--</span></div>
      </div>

      <div class="panel pad">
        <div class="sect-head">
          <h2><span data-icon="list"></span>今日安排</h2>
          <div class="headtools">
            <span class="hint" id="planMeta">--</span>
            <button class="btn ghost sm" id="btnReplan" title="按当前设置重排今天还没开始的题"><span data-icon="refresh"></span>重排今日</button>
          </div>
        </div>
        <div class="items" id="items" role="listbox" aria-label="今日题目安排"><div class="empty">正在加载…</div></div>
        <div class="tip" style="margin-top:10px">↑ ↓ 选择题目 · Enter 打开写代码 · 点击右侧专注卡开始计时</div>
      </div>

      <div class="panel pad">
        <div class="sect-head"><h2><span data-icon="history"></span>最近记录</h2><span class="hint">完成状态决定复习间隔</span></div>
        <div id="recent"><div class="empty">还没有记录。</div></div>
      </div>
    </section>

    <aside class="side">
      <div class="panel timer" id="timerCard"><div class="empty">正在加载…</div></div>
      <div class="panel pad">
        <div class="sect-head"><h2><span data-icon="pulse"></span>今日节奏</h2><span class="hint" id="paceMeta">--</span></div>
        <div class="tip" id="rhythm">新题 25 分钟、复习 15 分钟。超时不算失败，先标记状态，明天会优先重排。</div>
        <div class="legend">
          <div class="lg ok"><i></i><div><b>独立完成</b><span>不看提示、不看题解 · 间隔最长</span></div></div>
          <div class="lg warn"><i></i><div><b>借提示完成</b><span>用过提示 · 1 天和 5 天后复习</span></div></div>
          <div class="lg info"><i></i><div><b>看题解后复现</b><span>看过参考 · 1 天和 4 天后复习</span></div></div>
          <div class="lg bad"><i></i><div><b>未完成</b><span>明天优先重新安排</span></div></div>
        </div>
      </div>
    </aside>
  </div>

  <div class="panel pad hidden" id="viewTopic">
    <div class="sect-head">
      <h2><span data-icon="grid"></span>专题练习</h2>
      <div class="tabs" role="tablist" aria-label="专题分组方式">
        <button class="tab on" id="topicGroupBtn" role="tab" aria-selected="true">按分组</button>
        <button class="tab" id="topicOfficialBtn" role="tab" aria-selected="false">按标签</button>
      </div>
    </div>
    <div class="tip" style="margin-bottom:14px">挑一个专题集中练：「加练」进今天计划（25 分钟/题），或「写代码」自由练习（全过 +10 XP）。</div>
    <div id="topicList"><div class="empty">正在加载专题…</div></div>
  </div>

  <div class="hidden" id="viewReport">
    <div class="reportgrid">
      <div class="panel pad">
        <div class="sect-head"><h2><span data-icon="chart"></span>最近 7 天</h2><span class="hint" id="weekMeta">--</span></div>
        <div id="weekChart"><div class="empty">正在加载…</div></div>
      </div>
      <div class="panel pad">
        <div class="sect-head"><h2><span data-icon="fingerprint"></span>失败指纹（近 14 天）</h2><span class="hint">规则归因 + 教练归因，驱动迁移排题</span></div>
        <div id="fingerBox"><div class="empty">暂无失败记录。</div></div>
      </div>
      <div class="panel pad reportwide">
        <div class="sect-head"><h2><span data-icon="archive"></span>复盘档案</h2><span class="hint">教练点评 / 考试 / 面试</span></div>
        <div id="reportList"><div class="empty">正在加载…</div></div>
      </div>
    </div>
  </div>

  <footer>本地运行 · 数据保存在 data/state.db · 关闭页面不会丢失进度</footer>
</div>

<div class="overlay hidden" id="overlay">
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
    <div class="mhead"><h3 id="modalTitle"></h3>
      <button class="mclose" id="modalClose" aria-label="关闭"><span data-icon="close"></span></button></div>
    <div class="mbody" id="modalBody"></div>
  </div>
</div>

<div class="ws hidden" id="ws">
  <div class="wshead">
    <div class="wsleft">
      <button class="iconbtn" id="wsBack" title="返回仪表盘（Esc）" aria-label="返回仪表盘"><span data-icon="back"></span></button>
      <div class="wstitle">
        <b id="wsTitle">#--</b>
        <span class="pill muted" id="wsDiff">--</span>
        <button class="btn ghost sm" id="wsStatement"><span data-icon="doc"></span>题面</button>
      </div>
    </div>
    <div class="wsmodes" id="wsModes" role="group" aria-label="代码模式">
      <button data-mode="acm" class="on" aria-pressed="true">ACM 模式</button>
      <button data-mode="core" aria-pressed="false">核心代码模式</button>
    </div>
    <div class="wsright">
      <span class="pcchip" id="wsPc" title="后台自动预编译，无需手动操作"><i></i>预编译待命</span>
      <button class="btn ghost" id="wsReset"><span data-icon="refresh"></span><span class="btnlabel">重置模板</span></button>
      <button class="btn" id="wsSave">保存<kbd>Ctrl+S</kbd></button>
      <button class="btn primary" id="wsRun"><span data-icon="play"></span>运行全部用例<kbd>Ctrl+↵</kbd></button>
    </div>
  </div>
  <div class="wsbody" id="wsBody">
    <div class="wspanel">
      <div class="edtop"><span id="wsFile">--</span><span id="wsModeDoc">--</span></div>
      <div class="edwrap">
        <div class="gutter"><div id="wsGutter"></div></div>
        <div class="edmain">
          <pre class="edhl" id="wsHl" aria-hidden="true"></pre>
          <textarea id="wsArea" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off" aria-label="代码编辑器"></textarea>
        </div>
      </div>
      <div class="edstatus"><span id="wsPos">行 1，列 1</span><span id="wsSaveState">就绪</span></div>
    </div>
    <button class="split" id="wsSplit" role="separator" aria-orientation="vertical"
      aria-label="拖动调整编辑器与结果区宽度" title="拖动调整宽度，双击复位"></button>
    <div class="wspanel respanel">
      <div class="reshead2">
        <div class="tabs" id="wsRightTabs" role="tablist" aria-label="结果面板">
          <button class="tab on" data-rt="cases" role="tab" aria-selected="true">用例结果</button>
          <button class="tab" data-rt="coach" role="tab" aria-selected="false">教练点评</button>
        </div>
        <span class="pill muted" id="wsBest">尚未运行</span>
      </div>
      <div id="wsCasesPane" style="display:flex;flex-direction:column;flex:1;min-height:0">
        <div class="metrics hidden" id="wsMetrics"></div>
        <div class="caselist" id="wsCases"><div class="empty">正在加载…</div></div>
      </div>
      <div id="wsCoachPane" class="hidden" style="flex:1;overflow:auto;min-height:0">
        <div class="caseintro">教练会先跑一遍官方用例，再基于<b>真实运行数据</b>点评代码质量、思路与训练方法。
          <span id="wsCoachProvider" class="codestate"></span></div>
        <div class="coachbar">
          <button class="btn primary" id="wsCoachBtn"><span data-icon="spark"></span>让教练看看这份代码</button>
          <span class="codestate" id="wsCoachState"></span>
        </div>
        <div class="md" id="wsCoachOut"></div>
        <div id="wsCoachAdj"></div>
      </div>
    </div>
  </div>
</div>

<div class="ws hidden" id="examShell">
  <div class="wshead">
    <div class="wsleft">
      <button class="iconbtn" id="examBack" aria-label="退出考试"><span data-icon="back"></span></button>
      <div class="wstitle"><b>模拟考试</b><span class="pill info" id="examSourcePill">精选池</span></div>
    </div>
    <div class="wsright">
      <span class="chip dim clockchip" id="examClock">--:--</span>
      <button class="btn primary" id="examSubmit">交卷</button>
    </div>
  </div>
  <div class="examconfig" id="examConfig">
    <div class="panel pad setupcard">
      <div class="sect-head"><h2><span data-icon="exam"></span>配置本场考试</h2></div>
      <div class="grid2">
        <div class="field"><label for="examMedium">中等题</label><input type="number" id="examMedium" min="1" max="3" value="2"></div>
        <div class="field"><label for="examHard">困难题</label><input type="number" id="examHard" min="0" max="2" value="1"></div>
      </div>
      <div class="field"><label for="examMinutes">时长（分钟）</label><input type="number" id="examMinutes" min="30" max="120" value="60"></div>
      <div class="field"><label for="examSource">题源</label>
        <select id="examSource"><option value="pool">精选池（离线，332 题）</option><option value="online">全题库在线随机（需联网）</option></select>
      </div>
      <div class="tip">考试只展示输入样例，不下发期望输出；运行只告诉你「过/没过与第几个用例」，不落盘、不影响练习数据。</div>
      <div class="mfoot"><button class="btn primary lg" id="examStartBtn"><span data-icon="play"></span>开始考试</button></div>
    </div>
  </div>
  <div class="exambody hidden" id="examBody">
    <div class="examleft">
      <div class="examtabbar" id="examTabs" role="tablist" aria-label="考试题目"></div>
      <div class="examstmt" id="examStmt"></div>
    </div>
    <div class="examright">
      <div class="edtop"><span id="examTitle">--</span><span>核心代码模式</span></div>
      <div class="edwrap" style="flex:1;min-height:0">
        <textarea class="editor" id="examArea" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off"
          style="height:100%;min-height:240px" aria-label="考试代码编辑器"></textarea>
      </div>
      <div class="examactions">
        <button class="btn primary" id="examRun"><span data-icon="play"></span>运行</button>
        <span class="codestate" id="examRes">未运行</span>
      </div>
    </div>
  </div>
</div>

<div class="ws hidden" id="interviewShell">
  <div class="wshead">
    <div class="wsleft">
      <button class="iconbtn" id="interviewBack" aria-label="退出面试"><span data-icon="back"></span></button>
      <div class="wstitle"><b>手撕面试</b><span class="pill warn">严格模式</span></div>
    </div>
    <div class="wsright">
      <span class="chip dim clockchip" id="interviewClock">--:--</span>
      <button class="btn primary" id="interviewSubmit">提交并结束</button>
    </div>
  </div>
  <div class="examconfig" id="interviewConfig">
    <div class="panel pad setupcard">
      <div class="sect-head"><h2><span data-icon="mic"></span>面试设置</h2></div>
      <div class="field"><label for="interviewMinutes">时长（分钟）</label><input type="number" id="interviewMinutes" min="15" max="90" value="35"></div>
      <div class="field"><label for="interviewDiff">难度</label>
        <select id="interviewDiff"><option value="mixed">混合</option><option value="easy">简单</option><option value="medium">中等</option><option value="hard">困难</option></select>
      </div>
      <div class="tip">锁定核心代码模式，隐藏提示/参考/重置；先口述思路，再限时手撕。</div>
      <div class="mfoot"><button class="btn primary lg" id="interviewStartBtn"><span data-icon="play"></span>开始面试</button></div>
    </div>
  </div>
  <div class="examconfig hidden" id="interviewOutline">
    <div class="panel pad setupcard wide">
      <div class="sect-head"><h2><span data-icon="mic"></span>口述思路（限时 3 分钟）</h2></div>
      <div class="field"><label for="outlineText">思路 / 数据结构 / 时间复杂度 / 边界条件</label>
        <textarea id="outlineText" rows="8" placeholder="例：用哈希表记录前缀和…… 时间 O(n)，空间 O(n)…… 边界：空数组、全 0……"></textarea></div>
      <div class="mfoot"><button class="btn primary lg" id="outlineSubmit">提交思路，开始手撕</button></div>
    </div>
  </div>
  <div class="exambody hidden" id="interviewBody">
    <div class="examleft"><div class="examstmt" id="interviewStmt"></div></div>
    <div class="examright">
      <div class="edtop"><span id="interviewTitle">--</span><span>核心代码模式（锁定）</span></div>
      <div class="edwrap" style="flex:1;min-height:0">
        <textarea class="editor" id="interviewArea" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off"
          style="height:100%;min-height:240px" aria-label="面试代码编辑器"></textarea>
      </div>
      <div class="examactions">
        <button class="btn primary" id="interviewRun"><span data-icon="play"></span>运行</button>
        <span class="codestate" id="interviewRes">未运行</span>
      </div>
    </div>
  </div>
</div>

<div class="overlay top hidden" id="confirmOverlay">
  <div class="modal confirm" role="alertdialog" aria-modal="true" aria-labelledby="confirmTitle" aria-describedby="confirmText">
    <div class="mhead"><h3 id="confirmTitle">确认</h3></div>
    <div class="mbody">
      <p class="confirmtext" id="confirmText"></p>
      <div class="mfoot">
        <button class="btn" id="confirmNo">取消</button>
        <button class="btn primary" id="confirmYes">确定</button>
      </div>
    </div>
  </div>
</div>

<div class="toastwrap" id="toast" aria-live="polite" aria-atomic="false"></div>

<script>
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v == null ? "" : v).replace(/[&<>"']/g, (c) => (
  {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]
));
const ICON_PATHS = {
  gear:'<line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/><circle cx="9" cy="7" r="2.1"/><circle cx="15" cy="12" r="2.1"/><circle cx="8" cy="17" r="2.1"/>',
  refresh:'<path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1"/><polyline points="20.5 3.5 20.5 9 15 9"/>',
  sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  moon:'<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  medal:'<circle cx="12" cy="15" r="5"/><path d="M8.6 10.4L6 3h12l-2.6 7.4"/>',
  flame:'<path d="M12 22c3.9 0 6-2.6 6-6 0-4-3-5.2-3-9 0 0-3 1.6-3 5 0-1.5-1-3-1-3-2 2-5 4.2-5 7 0 3.4 2.1 6 6 6z"/>',
  doc:'<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><polyline points="14 3 14 8 19 8"/><line x1="9" y1="13" x2="15" y2="13"/><line x1="9" y1="17" x2="13" y2="17"/>',
  bulb:'<path d="M9.2 18h5.6M10.2 21h3.6M12 3a6 6 0 0 0-3.4 10.9c.6.5.9 1.2.9 1.9V16h5v-.2c0-.7.3-1.4.9-1.9A6 6 0 0 0 12 3z"/>',
  book:'<path d="M2 4.5h5.5A3.5 3.5 0 0 1 11 8v12a2.8 2.8 0 0 0-2.8-2.8H2z"/><path d="M22 4.5h-5.5A3.5 3.5 0 0 0 13 8v12a2.8 2.8 0 0 1 2.8-2.8H22z"/>',
  play:'<polygon points="6.5 4.5 20 12 6.5 19.5"/>',
  code:'<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
  check:'<polyline points="20 6.5 9.5 17 4 11.5"/>',
  close:'<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
  chev:'<polyline points="9.5 18 15.5 12 9.5 6"/>',
  plus:'<line x1="12" y1="5.5" x2="12" y2="18.5"/><line x1="5.5" y1="12" x2="18.5" y2="12"/>',
  back:'<line x1="20" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
  clock:'<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.6 14"/>',
  target:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.2"/><circle cx="12" cy="12" r="1"/>',
  layers:'<polygon points="12 3 21 8 12 13 3 8"/><polyline points="3 13 12 18 21 13"/>',
  list:'<line x1="9" y1="6" x2="20" y2="6"/><line x1="9" y1="12" x2="20" y2="12"/><line x1="9" y1="18" x2="20" y2="18"/><circle cx="4.5" cy="6" r="1.2"/><circle cx="4.5" cy="12" r="1.2"/><circle cx="4.5" cy="18" r="1.2"/>',
  history:'<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><polyline points="3.5 3.5 3.5 9 9 9"/><polyline points="12 8 12 12 15 14"/>',
  pulse:'<polyline points="2 12 6 12 9 5 13 19 16 12 22 12"/>',
  grid:'<rect x="3.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.6"/>',
  chart:'<line x1="3.5" y1="20" x2="20.5" y2="20"/><rect x="5.5" y="10" width="3.4" height="7" rx="1"/><rect x="10.8" y="5.5" width="3.4" height="11.5" rx="1"/><rect x="16.1" y="13" width="3.4" height="4" rx="1"/>',
  fingerprint:'<path d="M12 4a8 8 0 0 0-8 8v3"/><path d="M20 12a8 8 0 0 0-4-6.9"/><path d="M8 12a4 4 0 0 1 8 0v3a5 5 0 0 1-1 3"/><path d="M12 12v4a3 3 0 0 1-3 3"/><path d="M5 18a9 9 0 0 0 1.5 3"/>',
  archive:'<rect x="3" y="4" width="18" height="4.5" rx="1.4"/><path d="M4.8 8.5V19a1.5 1.5 0 0 0 1.5 1.5h11.4A1.5 1.5 0 0 0 19.2 19V8.5"/><line x1="10" y1="12.5" x2="14" y2="12.5"/>',
  spark:'<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M18.5 16.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z"/>',
  exam:'<path d="M8 3h8a1.5 1.5 0 0 1 1.5 1.5V20a1.5 1.5 0 0 1-1.5 1.5H8A1.5 1.5 0 0 1 6.5 20V4.5A1.5 1.5 0 0 1 8 3z"/><line x1="9.5" y1="8" x2="14.5" y2="8"/><line x1="9.5" y1="12" x2="14.5" y2="12"/><line x1="9.5" y1="16" x2="12.5" y2="16"/>',
  mic:'<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0"/><line x1="12" y1="18" x2="12" y2="21"/>',
  warn:'<path d="M12 3.5L21.5 20H2.5z"/><line x1="12" y1="9.5" x2="12" y2="14"/><circle cx="12" cy="17" r=".6"/>',
  info:'<circle cx="12" cy="12" r="9"/><line x1="12" y1="11" x2="12" y2="16.5"/><circle cx="12" cy="7.8" r=".7"/>'
};
function icon(name, extra){
  return '<svg class="ico' + (extra ? " " + extra : "") + '" viewBox="0 0 24 24" aria-hidden="true">' +
    (ICON_PATHS[name] || "") + '</svg>';
}
document.querySelectorAll("[data-icon]").forEach(el => { el.innerHTML = icon(el.dataset.icon); });

const STATUS = {
  pending:["未开始","muted"], doing:["进行中","live"], done:["已完成","ok"],
  unfinished:["未完成","bad"], expired:["已过期","muted"]
};
const RESULT = {
  done:["独立完成","ok"], hinted:["借提示完成","warn"],
  rewritten:["看题解后复现","info"], unfinished:["未完成","bad"]
};
function diffClass(d){
  const s = String(d || "");
  if(/简单|easy/i.test(s)) return "easy";
  if(/困难|hard/i.test(s)) return "hard";
  return "mid";
}
let state = null, selectedId = null, busy = false, lastRefresh = 0;

/* ---------------- 主题 ---------------- */
const THEME_KEY = "hot100.theme";
function applyTheme(t){
  document.documentElement.dataset.theme = t;
  const meta = document.querySelector('meta[name="theme-color"]');
  if(meta) meta.content = t === "dark" ? "#0c1613" : "#f2f8f5";
  const btn = $("#btnTheme");
  if(btn){
    btn.setAttribute("aria-pressed", String(t === "dark"));
    btn.setAttribute("aria-label", t === "dark" ? "切换浅色模式" : "切换深色模式");
  }
}
try{ applyTheme(localStorage.getItem(THEME_KEY) === "dark" ? "dark" : "light"); }catch(e){ applyTheme("light"); }
$("#btnTheme").addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  applyTheme(next);
  try{ localStorage.setItem(THEME_KEY, next); }catch(e){}
});

/* ---------------- 提示条（可堆叠，不再互相覆盖） ---------------- */
function toast(msg, kind){
  const wrap = $("#toast");
  const el = document.createElement("div");
  el.className = "toast" + (kind ? " " + kind : "");
  el.innerHTML = icon(kind === "bad" ? "warn" : kind === "warn" ? "warn" : "info") + "<span>" + esc(msg) + "</span>";
  wrap.appendChild(el);
  while(wrap.children.length > 4) wrap.removeChild(wrap.firstElementChild);
  requestAnimationFrame(() => el.classList.add("show"));
  const life = kind === "bad" ? 4200 : 2800;
  setTimeout(() => {
    el.classList.remove("show");
    setTimeout(() => el.remove(), 240);
  }, life);
}

/* ---------------- 确认对话框（替代浏览器原生 confirm） ---------------- */
let confirmResolve = null, confirmReturnFocus = null;
function askConfirm(title, text, okLabel, danger){
  return new Promise(resolve => {
    confirmResolve = resolve;
    confirmReturnFocus = document.activeElement;
    $("#confirmTitle").textContent = title;
    $("#confirmText").textContent = text;
    const yes = $("#confirmYes");
    yes.textContent = okLabel || "确定";
    yes.className = "btn " + (danger ? "danger" : "primary");
    $("#confirmOverlay").classList.remove("hidden");
    requestAnimationFrame(() => yes.focus());
  });
}
function settleConfirm(v){
  if(!confirmResolve) return;
  const r = confirmResolve; confirmResolve = null;
  $("#confirmOverlay").classList.add("hidden");
  if(confirmReturnFocus && confirmReturnFocus.isConnected){ confirmReturnFocus.focus(); confirmReturnFocus = null; }
  r(v);
}
$("#confirmYes").addEventListener("click", () => settleConfirm(true));
$("#confirmNo").addEventListener("click", () => settleConfirm(false));
$("#confirmOverlay").addEventListener("mousedown", e => { if(e.target.id === "confirmOverlay") settleConfirm(false); });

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
  const dl = $("#deadlineChip");
  dl.textContent = "截止 " + state.deadline;
  dl.className = "chip " + (state.days_left <= 0 ? "bad" : "dim");
  $("#statDone").textContent = done + " / " + total;
  $("#statToday").textContent = p.sessions_today || 0;
  $("#statMinutes").textContent = p.minutes_today || 0;
  $("#statLeft").textContent = p.remaining || 0;
  const pct = total ? Math.round(done * 100 / total) : 0;
  $("#globalBar").style.width = pct + "%";
  $("#progressText").innerHTML = "总进度 <b>" + pct + "%</b> · 还剩 " + (p.remaining || 0) + " 题";
  $("#paceText").textContent = "距截止 " + state.days_left + " 天 · 今日目标 " + state.target_new + " 道新题";
  $("#planMeta").textContent = "新题 " + state.items.filter(i=>i.kind==="new").length +
    " · 复习 " + state.items.filter(i=>i.kind==="review").length +
    " · 预计 " + state.planned_minutes + " 分钟";
  $("#paceMeta").textContent = state.session_start + "–" + state.session_end;
  renderHero();

  const warn = $("#warnBox");
  if(state.warnings && state.warnings.length){
    warn.classList.remove("hidden");
    warn.innerHTML = icon("warn") + "<div>" + state.warnings.map(w => esc(w)).join("<br>") + "</div>";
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
  $("#heroStreak").innerHTML = icon("flame") + (m.streak || 0) + " 天";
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
      '<div class="bico">' + (BADGE_ICONS[b.id] || "🏅") + '</div>' +
      '<b>' + esc(b.name) + '</b><span>' + esc(b.desc) + '</span>' +
      '<span class="pill ' + (b.unlocked ? "ok" : "muted") + '">' +
      (b.unlocked ? "已解锁" : "未解锁") + '</span></div>').join("") + '</div>';
    openModal("徽章墙", html, true);
  }catch(e){ toast(e.message, "bad"); }
}
$("#btnBadges").addEventListener("click", openBadges);

/* ---------------- 导航与专题 ---------------- */
let activeView = "practice", topicTag = "group", topicData = null;
function switchView(view){
  const btn = document.querySelector('#navTabs [data-view="' + view + '"]');
  if(btn && btn.dataset.locked){ toast("该功能将在后续阶段开放", "warn"); return; }
  if(view === "exam"){ openExam(); return; }
  if(view === "interview"){ openInterview(); return; }
  activeView = view;
  document.querySelectorAll("#navTabs .tab").forEach(t => {
    const on = t.dataset.view === view;
    t.classList.toggle("on", on);
    t.setAttribute("aria-selected", String(on));
  });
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
  $("#topicGroupBtn").classList.toggle("on", topicTag === "group");
  $("#topicOfficialBtn").classList.toggle("on", topicTag === "official");
  $("#topicGroupBtn").setAttribute("aria-selected", String(topicTag === "group"));
  $("#topicOfficialBtn").setAttribute("aria-selected", String(topicTag === "official"));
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
    '<button class="thead-btn" aria-expanded="false"><b>' + esc(t.name) + '</b>' +
    '<span class="headtools"><span class="pill ' + (t.done === t.count ? 'ok' : 'muted') + '">' +
    t.done + '/' + t.count + '</span><span class="chev">' + icon("chev") + '</span></span></button>' +
    '<div class="tprog"><i style="width:' + (t.count ? Math.round(t.done*100/t.count) : 0) + '%"></i></div>' +
    '<div class="topicproblems"><div class="tprobs">' + t.problems.map(p =>
      '<div class="tprob' + (p.status === "done" ? ' done' : '') + '">' +
      '<span class="tt">#' + p.id + ' ' + esc(p.title) + ' · <span class="diff ' + diffClass(p.difficulty) + '">' +
      esc(p.difficulty) + '</span></span>' +
      '<span class="tbtn">' +
      '<button class="mini" data-add="' + p.id + '">' + icon("plus", "sm") + '加练</button>' +
      '<button class="mini" data-code="' + p.id + '">' + icon("code", "sm") + '写代码</button>' +
      '</span></div>').join("") + '</div></div></div>').join("") + '</div>';
  $("#topicList").querySelectorAll(".topiccard").forEach(card => {
    const head = card.querySelector(".thead-btn");
    head.addEventListener("click", () => {
      const open = card.classList.toggle("open");
      head.setAttribute("aria-expanded", String(open));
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
  }catch(e){ toast(e.message, "bad"); }
}
function openTopicPractice(pid){
  const p = (topicData.topics || []).flatMap(t => t.problems).find(x => x.id === pid);
  if(!p){ toast("找不到题目", "bad"); return; }
  openWorkspace({problem_id: p.id, title: p.title, difficulty: p.difficulty, free: true});
}

/* ---------------- 教练与复盘报告 ---------------- */
const FINGER_LABEL = {boundary:"边界遗漏", complexity:"复杂度超标", api_misuse:"节点/接口误用",
  format:"输出格式", wrong_answer:"思路偏差", pattern_miss:"模式识别"};
const ADJ_LABEL = {focus_tags:"重点专题", daily_target:"每日目标题数", deadline:"截止日期",
  exam_cadence:"考试频率", max_new_per_day:"每日新题上限"};
const KIND_LABEL = {review:"代码点评", exam:"考试复盘", interview:"面试复盘",
  followups:"面试追问", followup_score:"追问评分"};
let coachCfg = null;

async function ensureCoachConsent(){
  try{ coachCfg = await api("/api/coach/config"); }catch(e){ toast(e.message, "bad"); return false; }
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
      catch(e){ toast(e.message, "bad"); resolve(false); }
    };
  });
}

function renderCoachAdj(adj, box){
  if(!adj || !Object.keys(adj).length){ box.innerHTML = ""; return; }
  box.innerHTML = '<div class="caseintro" style="margin-top:14px"><b>教练建议调整训练计划</b>（勾选确认后才会生效）：</div>' +
    Object.keys(adj).map(k =>
      '<label class="check"><input type="checkbox" class="adjChk" data-k="' + esc(k) + '" checked>' +
      esc(ADJ_LABEL[k] || k) + '：<b>' + esc(JSON.stringify(adj[k])) + '</b></label>').join("") +
    '<div class="mfoot"><button class="btn primary adjApply">应用所选调整</button></div>';
  box.querySelector(".adjApply").onclick = async () => {
    const fields = {};
    box.querySelectorAll(".adjChk:checked").forEach(c => { fields[c.dataset.k] = adj[c.dataset.k]; });
    if(!Object.keys(fields).length){ toast("没有勾选任何调整", "warn"); return; }
    try{
      const r = await api("/api/coach/apply", {fields});
      toast("已应用：" + Object.keys(r.applied).map(k => ADJ_LABEL[k] || k).join("、"));
      if(r.note) toast(r.note, "warn");
      box.innerHTML = '<div class="donebox">已应用所选调整。</div>';
      refresh(true);
    }catch(e){ toast(e.message, "bad"); }
  };
}

async function coachReport(kind, id, title){
  try{
    toast("正在生成复盘报告…");
    const d = await api("/api/coach/report", {kind, id});
    openModal(title, '<div class="md">' + d.content_html + '</div><div id="reportAdj"></div>', true);
    renderCoachAdj(d.adjustments, $("#reportAdj"));
    if(d.note) toast(d.note, "warn");
  }catch(e){ toast(e.message, "bad"); }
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
    days.push({key, label: key.slice(5), today: i === 0, ...(week[key] || {done:0, minutes:0})});
  }
  const goal = (state && state.planned_minutes) || 0;
  const scale = Math.max(30, goal, ...days.map(x => x.minutes));
  const W = 640, H = 176, bw = 54, gap = (W - 7*bw) / 8, base = 128, top = 96;
  let svg = '<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="最近 7 天练习分钟数柱状图">';
  if(goal > 0){
    const gy = base - Math.round(goal / scale * top);
    svg += '<line class="goal" x1="' + (gap/2) + '" y1="' + gy + '" x2="' + (W - gap/2) + '" y2="' + gy + '"/>' +
      '<text class="goaltx" x="' + (W - gap/2) + '" y="' + (gy - 5) + '" text-anchor="end">今日目标 ' + goal + ' 分钟</text>';
  }
  svg += '<line class="base" x1="' + (gap/2) + '" y1="' + base + '" x2="' + (W - gap/2) + '" y2="' + base + '"/>';
  days.forEach((x, i) => {
    const h = Math.max(3, Math.round(x.minutes / scale * top));
    const px = gap + i*(bw+gap), py = base - h;
    svg += '<rect class="bar' + (x.minutes ? ' on' : '') + (x.today ? ' today' : '') + '" x="' + px + '" y="' + py +
      '" width="' + bw + '" height="' + h + '" rx="6"><title>' + x.key + '：' + x.minutes + ' 分钟 · ' + x.done + ' 项完成</title></rect>' +
      '<text class="val" x="' + (px+bw/2) + '" y="' + (py-7) + '">' + (x.minutes ? x.minutes + "m" : "") + '</text>' +
      '<text class="day" x="' + (px+bw/2) + '" y="' + (base+18) + '">' + x.label + (x.today ? " ·今天" : "") + '</text>' +
      '<text class="cnt" x="' + (px+bw/2) + '" y="' + (base+33) + '">' + (x.done ? x.done + " 项" : "") + '</text>';
  });
  svg += '</svg>';
  const total = days.reduce((s,x) => s + x.minutes, 0);
  $("#weekChart").innerHTML = (total ? "" :
    '<div class="empty" style="padding:4px 2px 10px">最近 7 天还没有练习记录。完成一题后，这里会画出每天的分钟数。</div>') + svg;
  $("#weekMeta").textContent = "合计 " + total + " 分钟 · " + days.reduce((s,x) => s + x.done, 0) + " 项完成";
}
function renderFingers(fingers, labels){
  const box = $("#fingerBox");
  if(!fingers.length){ box.innerHTML = '<div class="empty">暂无失败记录。失败运行会自动归因到这里。</div>'; return; }
  const max = Math.max(...fingers.map(f => f.n));
  box.innerHTML = fingers.map((f, i) =>
    '<div class="finger" style="--fc:var(--h' + ((i % 6) + 1) + ')">' +
    '<span class="fl">' + esc(labels[f.tag] || FINGER_LABEL[f.tag] || f.tag) + '</span>' +
    '<div class="pbar"><i style="width:' + Math.round(f.n*100/max) + '%"></i></div>' +
    '<span class="fn">' + f.n + '</span></div>').join("");
}
function renderReportList(d){
  const box = $("#reportList");
  let html = "";
  (d.reviews || []).forEach(r => {
    html += '<div class="rrow click" data-review="' + r.id + '" role="button" tabindex="0"><div>' +
      '<span class="t">' + esc(KIND_LABEL[r.kind] || r.kind) + '</span> ' +
      '<span class="m">' + esc(r.ref_key) + '</span></div>' +
      '<div class="m"><span class="pill ' + (r.provider === "local" ? "muted" : "info") + '">' +
      esc(r.provider) + '</span> ' + esc((r.created_at || "").slice(5, 16)) + '</div></div>';
  });
  (d.exams || []).forEach(e => {
    html += '<div class="rrow click" data-exam="' + e.id + '" role="button" tabindex="0"><div>' +
      '<span class="t">考试 #' + e.id + '</span> <span class="m">得分 ' + (e.score == null ? "—" : e.score) +
      ' · ' + (e.passed || 0) + '/' + (e.total || 0) + '</span></div>' +
      '<div class="m">' + esc((e.created_at || "").slice(5, 16)) + (e.late ? ' · 超时' : '') + '</div></div>';
  });
  (d.interviews || []).forEach(v => {
    html += '<div class="rrow click" data-iv="' + v.id + '" role="button" tabindex="0"><div>' +
      '<span class="t">面试 #' + v.id + ' · 题 ' + v.problem_id + '</span> ' +
      '<span class="m">通过率 ' + (v.pass_rate == null ? "—" : v.pass_rate + "%") +
      ' · 印象分 ' + (v.impression == null ? "—" : v.impression) + '</span></div>' +
      '<div class="m">' + esc((v.created_at || "").slice(5, 16)) + '</div></div>';
  });
  box.innerHTML = html || '<div class="empty">还没有复盘档案。完成练习/考试/面试后，可请教练生成点评。</div>';
  const activate = (el, fn) => {
    el.addEventListener("click", fn);
    el.addEventListener("keydown", e => { if(e.key === "Enter" || e.key === " "){ e.preventDefault(); fn(); } });
  };
  box.querySelectorAll("[data-review]").forEach(el => activate(el, () => {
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
  box.querySelectorAll("[data-exam]").forEach(el => activate(el, async () => {
    try{
      const e = await api("/api/exam?id=" + el.dataset.exam);
      let html = '<div class="donebox"><b>得分 ' + e.score + '</b> · ' + e.passed + '/' + e.total +
        ' · 用时 ' + minutes(e.elapsed_sec) + ' 分钟' + (e.late ? ' · 超时提交' : '') + '</div>';
      html += e.problems.map(p => '<div class="rrow"><div><span class="t">#' + p.problem_id + ' ' + esc(p.title) +
        '</span> <span class="m">' + esc(p.difficulty) + '</span></div><div class="m">' +
        (p.pass_rate == null ? "未作答" : p.pass_rate + "%") + '</div></div>').join("");
      html += '<div class="mfoot"><button class="btn primary" id="examReportCoach">' + icon("spark") + '生成教练复盘</button></div>';
      openModal("考试 #" + e.exam_id, html);
      $("#examReportCoach").onclick = () => coachReport("exam", e.exam_id, "考试复盘 #" + e.exam_id);
    }catch(err){ toast(err.message, "bad"); }
  }));
  box.querySelectorAll("[data-iv]").forEach(el => activate(el, async () => {
    try{
      const v = await api("/api/interview?id=" + el.dataset.iv);
      let html = '<div class="donebox"><b>通过率 ' + v.pass_rate + '%</b> · 运行 ' + v.runs +
        ' 次 · 首跑 ' + (v.first_run_sec == null ? "—" : v.first_run_sec + " 秒") +
        ' · 印象分 ' + v.impression + '</div>';
      if(v.outline_text) html += '<div class="caseintro"><b>口述思路：</b>' + esc(v.outline_text) + '</div>';
      html += '<pre class="code">' + esc(v.code || "（无代码）") + '</pre>';
      html += '<div class="mfoot"><button class="btn primary" id="ivReportCoach">' + icon("spark") + '生成教练复盘</button></div>';
      openModal("面试 #" + v.interview_id + " · " + esc(v.title), html, true);
      $("#ivReportCoach").onclick = () => coachReport("interview", v.interview_id, "面试复盘 #" + v.interview_id);
    }catch(err){ toast(err.message, "bad"); }
  }));
}

/* ---------------- 模拟考试 ---------------- */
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
$("#examBack").addEventListener("click", async () => {
  if(await askConfirm("退出考试？", "未提交的作答会丢失，本场考试不计入复盘档案。", "退出考试", true)) closeExam();
});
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
  }catch(e){ toast(e.message, "bad"); }
}
function renderExamTabs(){
  $("#examTabs").innerHTML = exam.problems.map((p,i) =>
    '<button class="examtab' + (i===exam.cur?' on':'') + '" data-i="'+i+'" role="tab" aria-selected="' +
    (i===exam.cur) + '">#'+p.id+' · '+esc(p.difficulty)+'</button>').join("");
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
  $("#examRes").innerHTML = '<span class="spin"></span>判题中…';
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
    if(d.xp_gained) html += '<div class="donebox"><b>+' + d.xp_gained + ' XP</b></div>';
    (d.new_badges || []).forEach(b => { html += '<div class="donebox">解锁徽章：<b>' + esc(b.name) + '</b></div>'; });
    html += '<div class="mfoot"><button class="btn" id="examCoachBtn">' + icon("spark") + '生成复盘报告</button>' +
      '<button class="btn primary" id="examClose">关闭</button></div>';
    openModal("考试结果", html);
    $("#examClose").onclick = () => { closeModal(); closeExam(); refresh(true); };
    $("#examCoachBtn").onclick = () => coachReport("exam", exam.id, "考试复盘 #" + exam.id);
  }catch(e){ toast(e.message, "bad"); exam.submitting = false; }
}
$("#examSubmit").addEventListener("click", async () => {
  if(!exam.id || exam.submitting) return;
  if(!(await askConfirm("确定交卷？", "交卷后不能再修改答案，本场成绩会写入复盘档案。", "交卷"))) return;
  await doExamSubmit();
});
function tickExam(){
  if(!exam.deadline) return;
  const left = Math.max(0, Math.floor((exam.deadline.getTime() - Date.now())/1000));
  const chip = $("#examClock");
  chip.textContent = fmtClock(left);
  chip.classList.toggle("low", left <= 300);
  chip.classList.toggle("dim", left > 300);
  if(left <= 0){
    chip.textContent = "超时，自动交卷中…";
    doExamSubmit();
  }
}

/* ---------------- 手撕面试 ---------------- */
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
$("#interviewBack").addEventListener("click", async () => {
  if(await askConfirm("退出面试？", "本场面试将作废，不会记录成绩与复盘。", "退出面试", true)) closeInterview();
});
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
  }catch(e){ toast(e.message, "bad"); }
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
  }catch(e){ toast(e.message, "bad"); }
});
$("#interviewRun").addEventListener("click", async () => {
  if(!iv.id || iv.running) return;
  iv.running = true;
  $("#interviewRes").innerHTML = '<span class="spin"></span>判题中…';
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
    if(d.xp_gained) html += '<div class="donebox"><b>+' + d.xp_gained + ' XP</b></div>';
    (d.new_badges || []).forEach(b => { html += '<div class="donebox">解锁徽章：<b>' + esc(b.name) + '</b></div>'; });
    html += '<div id="followupBox"><div class="field"><label for="followupA">追问：请讲一下你的时间/空间复杂度与边界处理</label>' +
      '<textarea id="followupA" rows="3"></textarea></div></div>' +
      '<div class="mfoot"><button class="btn ghost" id="interviewClose">关闭</button>' +
      '<button class="btn" id="ivFollowCoach">教练追问（3 题）</button>' +
      '<button class="btn" id="ivCoachBtn">复盘报告</button>' +
      '<button class="btn primary" id="followupSubmit">提交追问</button></div>';
    openModal("面试结果", html, true);
    $("#interviewClose").onclick = () => { closeModal(); closeInterview(); refresh(true); };
    $("#followupSubmit").onclick = async () => {
      try{
        await api("/api/interview/followup", {interview_id:iv.id, answer:$("#followupA").value});
        toast("追问已记录");
        $("#followupSubmit").disabled = true;
      }catch(e){ toast(e.message, "bad"); }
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
            }catch(e){ toast(e.message, "bad"); }
          }
          if(ok) toast("已提交 " + ok + " 条追问回答");
        };
      }catch(e){ toast(e.message, "bad"); }
    };
  }catch(e){ toast(e.message, "bad"); iv.submitting = false; }
}
$("#interviewSubmit").addEventListener("click", async () => {
  if(!iv.id || iv.submitting) return;
  if(!(await askConfirm("确定提交并结束面试？", "提交后进入追问环节，本场代码不能再修改。", "提交并结束"))) return;
  await doInterviewSubmit();
});
function tickInterview(){
  if(!iv.deadline) return;
  const left = Math.max(0, Math.floor((iv.deadline.getTime() - Date.now())/1000));
  const chip = $("#interviewClock");
  chip.textContent = fmtClock(left);
  chip.classList.toggle("low", left <= 180);
  chip.classList.toggle("dim", left > 180);
  if(left <= 0){
    chip.textContent = "超时，自动提交中…";
    doInterviewSubmit();
  }
}

function renderItems(){
  const box = $("#items");
  const hadFocus = box.contains(document.activeElement);
  if(!state.items.length){
    box.innerHTML = '<div class="empty">今天没有待办。可能已经全部完成，或计划还没生成。</div>';
    return;
  }
  box.innerHTML = state.items.map(i => {
    const st = STATUS[i.status] || STATUS.pending;
    const res = itemResult(i);
    const dot = i.status === "done" ? "done" : (i.status === "doing" ? "doing" : (i.status === "unfinished" ? "unfinished" : ""));
    const sel = i.id === selectedId;
    const sub = [
      '<span class="tag ' + (i.kind === "new" ? "new" : "review") + '">' + (i.kind === "new" ? "新题" : "复习") + '</span>',
      '<span class="diff ' + diffClass(i.difficulty) + '">' + esc(i.difficulty) + '</span>',
      '<span>' + esc(i.group) + '</span>',
      i.hints_used ? '<span>提示 ' + i.hints_used + '/2</span>' : "",
      i.viewed_reference ? '<span>已看参考</span>' : "",
      res && RESULT[res] ? '<span>' + RESULT[res][0] + '</span>' : ""
    ].filter(Boolean).join("");
    return '<div class="item ' + i.status + (sel ? ' sel' : '') + '" data-id="' + i.id + '" role="option" ' +
      'aria-selected="' + sel + '" tabindex="' + (sel ? 0 : -1) + '">' +
      '<div class="time">' + esc(i.planned_start) + '<span>' + esc(i.planned_end) + '</span></div>' +
      '<div class="dot ' + dot + '"></div>' +
      '<div><div class="ititle"><span>' + esc(i.title) + '</span><em>#' + i.problem_id + '</em></div>' +
      '<div class="isub">' + sub + '</div></div>' +
      '<div class="istatus"><span class="pill ' + st[1] + '">' + st[0] + '</span></div>' +
      '</div>';
  }).join("");
  box.querySelectorAll(".item").forEach(el => {
    el.addEventListener("click", () => { selectedId = Number(el.dataset.id); renderItems(); renderTimer(); });
    el.addEventListener("keydown", e => {
      if(e.key === "Enter"){ e.preventDefault(); const i = state.items.find(x => x.id === Number(el.dataset.id)); if(i) openWorkspace(i); }
      else if(e.key === " "){ e.preventDefault(); selectedId = Number(el.dataset.id); renderItems(); renderTimer(); }
    });
  });
  if(hadFocus){
    const el = box.querySelector('.item[aria-selected="true"]');
    if(el) el.focus();
  }
}

function renderTimer(){
  const card = $("#timerCard");
  const i = currentItem();
  if(!i){ card.innerHTML = '<div class="empty">今天没有安排。可以在设置里重排计划，或直接去专题练习写题。</div>'; return; }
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
  ].filter(Boolean);

  let html = '<div class="thead"><div>' +
    '<span class="kicker">' + icon(i.id === state.current_item_id ? "clock" : "target", "sm") +
    (i.id === state.current_item_id ? "正在计时" : "选中题目") + '</span>' +
    '<h2>#' + i.problem_id + ' ' + esc(i.title) + '</h2>' +
    '<div class="meta">' + esc(i.group) + ' · <span class="diff ' + diffClass(i.difficulty) + '">' +
    esc(i.difficulty) + '</span> · ' + esc(i.planned_start) + '–' + esc(i.planned_end) + '</div>' +
    '</div><span class="pill ' + st[1] + '">' + st[0] + '</span></div>' +
    '<div class="clock' + (over ? " over" : "") + '"><b id="clockMain">' + fmtClock(elapsed) + '</b>' +
    '<span>' + (over ? "已超时 " : "已用时 / 上限 ") + fmtClock(limit) + '</span></div>' +
    '<div class="tbar' + (over ? " over" : "") + '"><i id="tbarFill" style="width:' + Math.min(100, elapsed*100/limit) + '%"></i></div>';

  if(i.status === "done" && res){
    html += '<div class="donebox"><b>' + (RESULT[res] ? RESULT[res][0] : "已完成") + '</b>' +
      ' · 用时 ' + minutes(sess.elapsed_sec || elapsed) + ' 分钟' +
      (i.note ? '<br>备注：' + esc(i.note) : '') + '</div>';
  } else if(i.status === "unfinished"){
    html += '<div class="donebox bad"><b>已标记未完成</b><br>明天会优先重新排入。如果还想继续，可以重新开始计时。</div>';
  } else if(extras.length){
    html += '<div class="extras">' + extras.map(x => '<span class="chip dim">' + esc(x) + '</span>').join("") + '</div>';
  }

  const startable = i.status === "pending" || i.status === "unfinished";
  html += '<div class="actions">';
  if(startable) html += '<button class="btn primary lg" data-act="start">' + icon("play", "fill") + '开始计时</button>';
  if(i.status !== "done"){
    html += '<button class="btn ' + (startable ? "" : "primary lg") + '" data-act="code">' + icon("code") + '写代码</button>';
    html += '<button class="btn soft" data-act="finish">' + icon("check") + '完成本题</button>';
  } else {
    html += '<button class="btn primary lg" data-act="code">' + icon("code") + '查看代码</button>';
  }
  html += '</div><div class="reslist">' +
    '<button class="btn ghost sm" data-act="statement">' + icon("doc", "sm") + '题面</button>' +
    '<button class="btn ghost sm" data-act="hint">' + icon("bulb", "sm") + '提示</button>' +
    '<button class="btn ghost sm" data-act="reference">' + icon("book", "sm") + '参考答案</button>' +
    '</div>';
  card.innerHTML = html;
  card.querySelectorAll("[data-act]").forEach(el => el.addEventListener("click", () => act(el.dataset.act, i)));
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
      ' <span class="pill ' + rr[1] + '">' + rr[0] + '</span></div>' +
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
    if(!silent) toast("连接训练器失败：" + e.message, "bad");
  }
}

/* ---------------- 弹层 ---------------- */
let lastFocus = null;
function openModal(title, html, wide){
  if($("#overlay").classList.contains("hidden")) lastFocus = document.activeElement;
  $("#modalTitle").textContent = title;
  $("#modalBody").innerHTML = html;
  document.querySelector("#overlay .modal").classList.toggle("wide", !!wide);
  $("#overlay").classList.remove("hidden");
  requestAnimationFrame(() => {
    const f = $("#modalBody").querySelector("input:not([type=hidden]),textarea,select,button");
    (f || $("#modalClose")).focus();
  });
}
function closeModal(){
  $("#overlay").classList.add("hidden");
  document.querySelector("#overlay .modal").classList.remove("wide");
  if(lastFocus && lastFocus.isConnected){ lastFocus.focus(); lastFocus = null; }
}
$("#modalClose").addEventListener("click", closeModal);
$("#overlay").addEventListener("mousedown", (e) => { if(e.target.id === "overlay") closeModal(); });
function trapTab(e, root){
  if(e.key !== "Tab") return;
  const f = root.querySelectorAll('button,input,textarea,select,a[href],[tabindex]:not([tabindex="-1"])');
  const list = Array.from(f).filter(el => !el.disabled && el.offsetParent !== null);
  if(!list.length) return;
  const first = list[0], last = list[list.length-1];
  if(e.shiftKey && document.activeElement === first){ e.preventDefault(); last.focus(); }
  else if(!e.shiftKey && document.activeElement === last){ e.preventDefault(); first.focus(); }
}
$("#overlay").addEventListener("keydown", e => trapTab(e, $("#overlay")));
$("#confirmOverlay").addEventListener("keydown", e => trapTab(e, $("#confirmOverlay")));

function overlayOpen(){
  return !$("#overlay").classList.contains("hidden") || !$("#confirmOverlay").classList.contains("hidden");
}
function shellOpen(){
  return !$("#ws").classList.contains("hidden") || !$("#examShell").classList.contains("hidden") ||
    !$("#interviewShell").classList.contains("hidden");
}
document.addEventListener("keydown", (e) => {
  if(e.key === "Escape"){
    if(!$("#confirmOverlay").classList.contains("hidden")){ settleConfirm(false); return; }
    if(!$("#overlay").classList.contains("hidden")){ closeModal(); return; }
    if(!$("#ws").classList.contains("hidden")) closeWorkspace();
    return;
  }
  if(overlayOpen() || shellOpen() || activeView !== "practice") return;
  const tag = (e.target.tagName || "").toLowerCase();
  if(tag === "input" || tag === "textarea" || tag === "select") return;
  if(e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
  if(!state || !state.items.length) return;
  e.preventDefault();
  const idx = state.items.findIndex(i => i.id === selectedId);
  const next = e.key === "ArrowDown" ? Math.min(state.items.length-1, idx+1) : Math.max(0, idx-1);
  selectedId = state.items[next].id;
  renderItems(); renderTimer();
  const el = $("#items").querySelector('.item[aria-selected="true"]');
  if(el) el.focus();
});

async function act(kind, item){
  if(kind === "start") return startItem(item);
  if(kind === "finish") return openFinish(item);
  if(kind === "statement") return openStatement(item);
  if(kind === "hint") return openHint(item);
  if(kind === "reference") return openReference(item);
  if(kind === "code") return openWorkspace(item);
}

async function startItem(i){
  try{
    await api("/api/start", {item_id:i.id});
    toast("开始计时，专注这一题。");
    await refresh(true);
  }catch(e){ toast(e.message, "bad"); }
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
    '<div class="field"><label for="finishNote">备注（可选）：卡在哪里、下次注意什么</label>' +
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
    }catch(e){ toast(e.message, "bad"); }
  };
}

async function openStatement(i){
  try{
    const data = await api("/api/statement?id=" + i.problem_id);
    openModal("#" + i.problem_id + " " + i.title, '<div class="md">' + data.html + '</div>');
  }catch(e){ toast(e.message, "bad"); }
}

async function openHint(i){
  try{
    const data = await api("/api/hint", {problem_id:i.problem_id, level:1});
    showHint(i, data);
  }catch(e){ toast(e.message, "bad"); }
}
function showHint(i, data){
  const more = data.level < data.total;
  const html = '<div class="hintbox"><b>提示 ' + data.level + ' / ' + data.total + '</b><br><br>' + esc(data.hint) + '</div>' +
    '<div class="mfoot">' +
    (more ? '<button class="btn" id="hintMore">' + icon("bulb") + '再给一条提示</button>' : '') +
    '<button class="btn ghost" id="hintRef">直接看参考题解</button>' +
    '<button class="btn primary" id="hintOk">知道了</button></div>';
  openModal("提示 · " + i.title, html);
  $("#hintOk").onclick = closeModal;
  if(more) $("#hintMore").onclick = async () => {
    try{
      const d = await api("/api/hint", {problem_id:i.problem_id, level:data.level + 1});
      showHint(i, d); refresh(true);
    }catch(e){ toast(e.message, "bad"); }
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
        '<div class="mfoot" style="margin:0 0 10px"><button class="btn ghost sm" id="copyRef">' + icon("doc", "sm") + '复制代码</button></div>' +
        '<pre class="code">' + esc(d.code) + '</pre>' +
        '<div class="mfoot"><button class="btn primary" id="refDone">关闭</button></div>';
      openModal("参考答案 · " + i.title, html, true);
      $("#refDone").onclick = closeModal;
      $("#copyRef").onclick = async () => {
        try{ await navigator.clipboard.writeText(d.code); toast("已复制"); }
        catch(e){ toast("复制失败，请手动选择", "warn"); }
      };
      refresh(true);
    }catch(e){ toast(e.message, "bad"); }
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
  document.querySelectorAll("#wsRightTabs .tab").forEach(b => {
    const on = b.dataset.rt === t;
    b.classList.toggle("on", on);
    b.setAttribute("aria-selected", String(on));
  });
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
    if(d.note) toast(d.note, "warn");
    if(d.fingers && d.fingers.length) toast("教练归因：" + d.fingers.map(t => FINGER_LABEL[t] || t).join("、"), "warn");
  }catch(e){ $("#wsCoachState").textContent = ""; toast(e.message, "bad"); }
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
    if(!silent) toast(e.message, "bad");
    return false;
  }
}
function scheduleSave(){
  clearTimeout(ws.saveTimer);
  ws.saveTimer = setTimeout(() => flushSave(true), 900);
}

function setModeButtons(){
  document.querySelectorAll("#wsModes button").forEach(b => {
    const on = b.dataset.mode === ws.mode;
    b.classList.toggle("on", on);
    b.setAttribute("aria-pressed", String(on));
  });
}
function loadCode(d){
  wsArea.value = d.code;
  wsArea.setSelectionRange(0, 0);
  wsArea.scrollTop = 0; wsArea.scrollLeft = 0;
  ws.dirty = false; ws.file = d.file; ws.errLine = 0;
  $("#wsFile").textContent = d.file;
  $("#wsSaveState").textContent = "就绪 · 整份文件可删改";
  $("#wsModeDoc").textContent = ws.mode === "acm"
    ? "完整程序：main + 输入输出 + 全部辅助函数，均可删改"
    : "力扣签名：class Solution / 设计类，节点类可删改";
  edRender(); edPos(); renderResults(); schedulePc();
}
async function openWorkspace(i){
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
  }catch(e){ toast(e.message, "bad"); closeWorkspace(); }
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
  }catch(e){ toast(e.message, "bad"); }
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
    btn.innerHTML = icon("warn") + '<span class="btnlabel">确认重置？</span>'; btn.classList.add("danger");
    setTimeout(() => {
      ws.resetArmed = false;
      btn.innerHTML = icon("refresh") + '<span class="btnlabel">重置模板</span>'; btn.classList.remove("danger");
    }, 3000);
    return;
  }
  ws.resetArmed = false; btn.innerHTML = icon("refresh") + '<span class="btnlabel">重置模板</span>'; btn.classList.remove("danger");
  try{
    const d = await api("/api/reset_code", {problem_id:ws.pid, mode:ws.mode});
    wsArea.value = d.code; ws.dirty = false;
    delete ws.results[ws.mode];
    edRender(); edPos(); renderResults(); schedulePc();
    $("#wsSaveState").textContent = "已重置为预生成模板";
    toast("已重置为预生成模板");
  }catch(e){ toast(e.message, "bad"); }
});

/* 编辑器 / 结果区 宽度分隔条 */
const SPLIT_KEY = "hot100.split";
const wsBody = $("#wsBody"), wsSplit = $("#wsSplit");
function setSplit(pct){
  const v = Math.min(74, Math.max(28, pct));
  wsBody.style.setProperty("--ws-left", v + "%");
  wsSplit.setAttribute("aria-valuenow", String(Math.round(v)));
  try{ localStorage.setItem(SPLIT_KEY, String(Math.round(v))); }catch(e){}
}
try{
  const saved = Number(localStorage.getItem(SPLIT_KEY));
  if(saved >= 28 && saved <= 74) wsBody.style.setProperty("--ws-left", saved + "%");
}catch(e){}
wsSplit.setAttribute("aria-valuemin", "28");
wsSplit.setAttribute("aria-valuemax", "74");
wsSplit.setAttribute("aria-valuenow", String(parseFloat(getComputedStyle(wsBody).getPropertyValue("--ws-left")) || 58));
wsSplit.addEventListener("pointerdown", e => {
  e.preventDefault();
  wsSplit.setPointerCapture(e.pointerId);
  document.body.classList.add("resizing");
  const rect = wsBody.getBoundingClientRect();
  const move = ev => setSplit((ev.clientX - rect.left) / rect.width * 100);
  const up = ev => {
    document.body.classList.remove("resizing");
    wsSplit.removeEventListener("pointermove", move);
    wsSplit.removeEventListener("pointerup", up);
    wsSplit.removeEventListener("pointercancel", up);
    try{ wsSplit.releasePointerCapture(ev.pointerId); }catch(err){}
  };
  wsSplit.addEventListener("pointermove", move);
  wsSplit.addEventListener("pointerup", up);
  wsSplit.addEventListener("pointercancel", up);
});
wsSplit.addEventListener("dblclick", () => setSplit(58));
wsSplit.addEventListener("keydown", e => {
  const cur = parseFloat(getComputedStyle(wsBody).getPropertyValue("--ws-left")) || 58;
  if(e.key === "ArrowLeft"){ e.preventDefault(); setSplit(cur - 2); }
  else if(e.key === "ArrowRight"){ e.preventDefault(); setSplit(cur + 2); }
  else if(e.key === "Home"){ e.preventDefault(); setSplit(58); }
});

function ringHtml(m){
  const pct = m.pass_rate, C = 2 * Math.PI * 34;
  const cls = pct >= 100 ? "ok" : pct >= 50 ? "warn" : "bad";
  return '<div class="ringbox ' + cls + '"><svg viewBox="0 0 84 84" width="96" height="96" role="img" aria-label="通过率 ' + pct + '%">' +
    '<circle class="ring-bg" cx="42" cy="42" r="34"/>' +
    '<circle class="ring-fg" cx="42" cy="42" r="34" stroke-linecap="round" ' +
    'stroke-dasharray="' + (C * pct / 100).toFixed(1) + ' ' + C.toFixed(1) + '" transform="rotate(-90 42 42)"/>' +
    '<text class="ring-val" x="42" y="40">' + pct + '%</text>' +
    '<text class="ring-lab" x="42" y="56">通过率</text></svg></div>';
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
    '<button class="casehead" aria-expanded="false"><span>用例 ' + (c.index || "") +
    '<span class="pill ' + cls + '">' + label + '</span></span>' +
    '<span class="casems">' + (row ? row.ms + " ms" : "") + '<span class="chev">' + icon("chev", "sm") + '</span></span></button>' +
    '<div class="casebody">' + body + '</div></div>';
}
function bindCases(){
  document.querySelectorAll("#wsCases .casehead").forEach(h =>
    h.addEventListener("click", () => {
      const open = h.parentElement.classList.toggle("open");
      h.setAttribute("aria-expanded", String(open));
    }));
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
  if(bad){ bad.classList.add("open"); bad.querySelector(".casehead").setAttribute("aria-expanded", "true"); }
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
      : "通过 " + m.passed + "/" + m.total + " · 通过率 " + m.pass_rate + "%",
      m.passed === m.total ? "" : "warn");
    if(d.xp_gained) toast("+" + d.xp_gained + " XP");
    (d.new_badges || []).forEach(b => toast("解锁徽章：" + b.name));
    if(d.fingers && d.fingers.length) toast("失败归因：" + d.fingers.map(t => FINGER_LABEL[t] || t).join("、"), "warn");
  }catch(e){
    toast(e.message, "bad");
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
    '<div class="field"><label for="cfgDeadline">截止日期</label><input id="cfgDeadline" type="date" value="' + esc(c.deadline) + '"></div>' +
    '<div class="field"><label for="cfgMaxNew">每日新题上限</label><input id="cfgMaxNew" type="number" min="1" max="12" value="' + c.max_new_per_day + '"></div>' +
    '<div class="field"><label for="cfgStart">练习开始</label><input id="cfgStart" type="time" value="' + esc(c.session_start) + '"></div>' +
    '<div class="field"><label for="cfgEnd">练习结束</label><input id="cfgEnd" type="time" value="' + esc(c.session_end) + '"></div>' +
    '<div class="field"><label for="cfgNewMin">新题分钟数</label><input id="cfgNewMin" type="number" min="5" max="60" value="' + c.new_slot_minutes + '"></div>' +
    '<div class="field"><label for="cfgRevMin">复习分钟数</label><input id="cfgRevMin" type="number" min="5" max="45" value="' + c.review_slot_minutes + '"></div>' +
    '<div class="field"><label for="cfgMaxRev">每日复习上限</label><input id="cfgMaxRev" type="number" min="0" max="5" value="' + c.max_reviews_per_day + '"></div>' +
    '<div class="field"><label for="cfgPort">仪表盘端口（重启生效）</label><input id="cfgPort" type="number" min="1024" max="65535" value="' + c.port + '"></div>' +
    '</div>' +
    '<label class="check"><input id="cfgNotify" type="checkbox"' + (c.notify ? " checked":"") + '>桌面提醒</label>' +
    '<label class="check"><input id="cfgOpen" type="checkbox"' + (c.open_dashboard ? " checked":"") + '>开始时自动打开仪表盘</label>' +
    '<div class="subhead"><h2>Agent 教练</h2><span id="cfgCoachState">--</span></div>' +
    '<div class="grid2">' +
    '<div class="field"><label for="cfgCoachProvider">后端</label><select id="cfgCoachProvider">' +
      '<option value="auto">auto（dsh → key → 本地）</option><option value="dsh">dsh 子进程</option>' +
      '<option value="http">HTTP（DeepSeek 等）</option><option value="local">本地规则版</option></select></div>' +
    '<div class="field"><label for="cfgCoachModel">模型</label><input id="cfgCoachModel" value="' + esc(c.coach_model || "deepseek-chat") + '"></div>' +
    '<div class="field"><label for="cfgCoachBase">Base URL</label><input id="cfgCoachBase" value="' + esc(c.coach_base_url || "https://api.deepseek.com") + '"></div>' +
    '<div class="field"><label for="cfgCoachTimeout">超时（秒）</label><input id="cfgCoachTimeout" type="number" min="10" max="300" value="' + (c.coach_timeout || 60) + '"></div>' +
    '<div class="field"><label for="cfgCoachDshCmd">dsh 命令</label><input id="cfgCoachDshCmd" value="' + esc(c.coach_dsh_cmd || "dsh") + '"></div>' +
    '<div class="field"><label for="cfgCoachDshArgs">dsh 参数（{prompt_file} 占位）</label><input id="cfgCoachDshArgs" value="' + esc(c.coach_dsh_args || "") + '"></div>' +
    '<div class="field"><label for="cfgCoachMax">每日模型调用上限</label><input id="cfgCoachMax" type="number" min="1" max="100" value="' + (c.coach_max_per_day || 10) + '"></div>' +
    '<div class="field"><label for="cfgCoachKey">API key（只写，不回显）</label><input id="cfgCoachKey" type="password" placeholder="留空保持不变" autocomplete="new-password"></div>' +
    '</div>' +
    '<label class="check"><input id="cfgCoachConsent" type="checkbox">同意将代码与题面发送到所配置的模型服务（仅在你点击点评/复盘时发送）</label>' +
    '<label class="check"><input id="cfgKeyClear" type="checkbox">清除已保存的 API key</label>' +
    '<div class="tip" style="margin-top:10px">改截止日期或时段后，点“保存并重排今日”，会把今天还没开始的题按新配置重新排。</div>' +
    '<div class="mfoot stickyfoot"><button class="btn" id="cfgCancel">取消</button>' +
    '<button class="btn primary" id="cfgSave">保存并重排今日</button></div>';
  openModal("设置", html, true);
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
        catch(e){ toast("教练设置保存失败：" + e.message, "bad"); }
      }
      try{ await api("/api/replan", {}); }catch(e){ toast("设置已保存；" + e.message, "warn"); }
      closeModal(); toast("设置已保存"); await refresh(true);
    }catch(e){ toast(e.message, "bad"); }
  };
}

async function replan(){
  if(!(await askConfirm("重排今日计划？", "按当前设置重排今天还没开始的题目，已开始或已完成的题不会动。", "重排今日"))) return;
  try{ await api("/api/replan", {}); toast("已重排"); await refresh(true); }
  catch(e){ toast(e.message, "bad"); }
}

$("#btnSettings").addEventListener("click", openSettings);
$("#btnReplan").addEventListener("click", replan);

refresh();
setInterval(tick, 1000);
setInterval(() => { if(Date.now() - lastRefresh > 3500 && !busy) refresh(true); }, 4000);
</script>
</body>
</html>
"""


def page() -> str:
    return PAGE