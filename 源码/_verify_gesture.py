# -*- coding: utf-8 -*-
"""手势回归测试（CDP 真实触摸 / 真实滚轮事件）——2026-12-07 新增。

为什么必须用 CDP：合成 TouchEvent 不触发真实 pointer 事件链，
此前 _verify_zoom.py 用合成事件，掩盖过真机 bug（脚本自述已注明）。
本脚本同时覆盖「触摸」与「触控板 wheel」两条通道，两种视口都跑。

守护的旧问题（曾反复出现）：
  1. 触控板双指滑动被当成缩放 → 双指「放大缩小 + 左右上下移动」全失灵
     （横向滑动 deltaY=0 还会一路放大到 33 倍）
  2. 浏览器接管手势发 pointercancel 后，pinch 状态不复位 → 后续手势全死
  3. 浏览器合并事件漏掉 touchstart → pinchD=0 → 捏合无响应 → 浏览器接管整页放大

用法：python3 _verify_gesture.py [html路径]
"""
import json, subprocess, sys, tempfile, os, time
from pathlib import Path

HTML = str(Path(sys.argv[1] if len(sys.argv) > 1 else str(Path.home()/'Desktop'/'写作'/'宇宙探索星图.html')).resolve())
AB = '/Users/evania/.workbuddy/binaries/node/workspace/node_modules/agent-browser/bin/agent-browser-darwin-arm64'
NODE = '/Users/evania/.workbuddy/binaries/node/versions/22.23.4-6/bin/node'

# —— 构建指纹：防止回归脚本测到浏览器缓存里的旧构建 ——
# Chrome 会缓存 file:// 页面，实测出现过「磁盘上是 79 对象新构建、浏览器返回 77 对象旧页面」
# 的情况，断言等于没测。手段：URL 带缓存击穿参数 + 打开后逐字比对 D 的 id 列表。
def _disk_fingerprint():
    src = Path(HTML).read_text(encoding='utf-8')
    i = src.find('const DATA_INJECT=')
    if i < 0:
        raise SystemExit('FAIL 磁盘上的 HTML 里找不到 DATA_INJECT，文件可能损坏')
    j = src.find('\n', i)
    arr = json.loads(src[i+len('const DATA_INJECT='):j].rstrip(';'))
    # v6 起注入结构为 {objects:[...], cn_milestones:{...}}；旧版为裸数组
    if isinstance(arr, dict):
        arr = arr.get('objects', [])
    return ','.join(str(o['id']) for o in arr)

def _fresh_url():
    st = os.stat(HTML)
    return 'file://' + HTML + '?v=%d.%d' % (st.st_mtime_ns, st.st_size)

def _assert_fresh(tries=8):
    want = _disk_fingerprint()
    last = ''
    for _ in range(tries):
        p = subprocess.run([AB, 'eval',
                            "JSON.stringify({ids:D.map(function(o){return o.id;}).join(','), n:D.length})"],
                           capture_output=True, text=True)
        last = (p.stdout or '').strip()
        if p.returncode == 0 and last:
            try:
                got = json.loads(last)
                while isinstance(got, str):
                    got = json.loads(got)
            except Exception:
                got = None
            if isinstance(got, dict):
                if got.get('ids') == want:
                    return
                print('FAIL 浏览器加载的是旧构建（缓存未击穿）')
                print('  磁盘对象数:', len(want.split(',')), '| 页面对象数:', got.get('n'))
                print('  缺失对象:', sorted(set(want.split(',')) - set(got.get('ids', '').split(',')))[:10])
                raise SystemExit(1)
        time.sleep(0.5)
    print('FAIL 构建指纹校验失败（页面未就绪或 D 未定义）:', last[:300])
    raise SystemExit(1)

MJS = r'''
import fs from 'fs';
const cdpUrl=fs.readFileSync(process.argv[2],'utf8').trim();
const httpBase=cdpUrl.replace(/^ws:\/\//,'http://').replace(/\/devtools\/browser\/.*$/,'');
const targets=await (await fetch(httpBase+'/json/list')).json();
const page=targets.find(t=>t.type==='page'&&t.url.startsWith('file:'));
if(!page){console.log('NO_PAGE');process.exit(1);}
const ws=new WebSocket(page.webSocketDebuggerUrl);
let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}};
await new Promise(r=>ws.onopen=r);
const send=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async expr=>(await send('Runtime.evaluate',{expression:expr,returnByValue:true})).result?.result?.value;

const MODE=process.argv[3];
const VW=MODE==='mobile'?390:1920, VH=MODE==='mobile'?844:1080;
await send('Emulation.setDeviceMetricsOverride', MODE==='mobile'
  ? {width:VW,height:VH,deviceScaleFactor:2,mobile:true}
  : {width:VW,height:VH,deviceScaleFactor:1,mobile:false});
await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
await new Promise(r=>setTimeout(r,400));
await ev("document.getElementById('veil').style.display='none'");

const RESET="panX=0;panY=0;tPanX=0;tPanY=0;yaw=-0.38;pitch=-1.12;tYaw=-0.38;tPitch=-1.12;zoom=1;tZoom=1;pinching=false;pinchD=0;pinchMid=null;panMode=false;dragging=false;activePointers.clear();";
const SNAP='JSON.stringify({zoom:+zoom.toFixed(3),panX:+panX.toFixed(1),panY:+panY.toFixed(1),yaw:+yaw.toFixed(4),pinching:pinching,pinchD:+(pinchD||0).toFixed(1),panMode:panMode,ptrs:activePointers.size,pageScale:+(window.visualViewport?.scale||1).toFixed(3),wheelMode:wheelMode})';
const snap=async()=>JSON.parse(await ev(SNAP));
const touch=(type,pts)=>send('Input.dispatchTouchEvent',{type,touchPoints:pts});
const wheel=(dx,dy,ctrl)=>send('Input.dispatchMouseEvent',{type:'mouseWheel',x:VW/2,y:VH/2,deltaX:dx,deltaY:dy,modifiers:ctrl?2:0,pointerType:'mouse'});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const CX=VW/2, CY=VH/2;
const out={mode:MODE,vw:VW,vh:VH};

// ============ 触摸通道 ============
// T1 单指短拖 = 旋转
await ev(RESET);
await touch('touchStart',[{x:CX,y:CY,id:1}]);
for(let s=1;s<=4;s++){await touch('touchMove',[{x:CX+20*s,y:CY+8*s,id:1}]);await wait(30);}
await touch('touchEnd',[]);await wait(100);
out.T1_rotate=await snap();

// T2 单指长按 520ms = 平移
await ev(RESET);
await touch('touchStart',[{x:CX,y:CY,id:2}]);
await wait(520);
for(let s=1;s<=4;s++){await touch('touchMove',[{x:CX+20*s,y:CY,id:2}]);await wait(30);}
await touch('touchEnd',[]);await wait(80);
out.T2_longpress_pan=await snap();

// T3 双指捏合 = 缩放，页面比例恒 1
await ev(RESET);
await touch('touchStart',[{x:CX-100,y:CY,id:11},{x:CX+100,y:CY,id:12}]);
await wait(50);
for(let s=1;s<=5;s++){await touch('touchMove',[{x:CX-100-30*s,y:CY,id:11},{x:CX+100+30*s,y:CY,id:12}]);await wait(30);}
await touch('touchEnd',[]);await wait(80);
out.T3_pinch=await snap();

// T4 双指同向平移 = 平移画面，缩放基本不变
await ev(RESET);
await touch('touchStart',[{x:CX-100,y:CY,id:21},{x:CX+100,y:CY,id:22}]);
await wait(50);
for(let s=1;s<=5;s++){await touch('touchMove',[{x:CX-100+15*s,y:CY,id:21},{x:CX+100+15*s,y:CY,id:22}]);await wait(30);}
await touch('touchEnd',[]);await wait(80);
out.T4_twofinger_pan=await snap();

// T5 捏合后单指旋转仍可用
await ev(RESET);
await touch('touchStart',[{x:CX-100,y:CY,id:41},{x:CX+100,y:CY,id:42}]);
await wait(50);
for(let s=1;s<=4;s++){await touch('touchMove',[{x:CX-100-25*s,y:CY,id:41},{x:CX+100+25*s,y:CY,id:42}]);await wait(30);}
await touch('touchEnd',[]);await wait(100);
await touch('touchStart',[{x:CX,y:CY,id:43}]);
for(let s=1;s<=4;s++){await touch('touchMove',[{x:CX+20*s,y:CY,id:43}]);await wait(30);}
await touch('touchEnd',[]);await wait(100);
out.T5_rotate_after_pinch=await snap();

// T6 浏览器合并事件：第二根手指落进 touchmove，没有 touchstart → 必须自愈
await ev(RESET);
await touch('touchStart',[{x:CX-100,y:CY,id:51}]);
await wait(40);
await touch('touchMove',[{x:CX-100,y:CY,id:51}]);await wait(30);
await touch('touchMove',[{x:CX-100,y:CY,id:51},{x:CX+100,y:CY,id:52}]);await wait(30);
await touch('touchMove',[{x:CX-160,y:CY,id:51},{x:CX+160,y:CY,id:52}]);await wait(30);
await touch('touchMove',[{x:CX-200,y:CY,id:51},{x:CX+200,y:CY,id:52}]);await wait(30);
await touch('touchEnd',[]);await wait(80);
out.T6_pinch_selfheal=await snap();

// T7 浏览器接管发 pointercancel → 状态必须复位，后续手势仍可用
await ev(RESET);
await touch('touchStart',[{x:CX-100,y:CY,id:61},{x:CX+100,y:CY,id:62}]);
await wait(50);
await touch('touchMove',[{x:CX-150,y:CY,id:61},{x:CX+150,y:CY,id:62}]);await wait(30);
await ev("document.querySelector('canvas').dispatchEvent(new PointerEvent('pointercancel',{bubbles:true,cancelable:true,pointerId:61,pointerType:'touch'}));");
await wait(60);
const cancelState=await snap();
await ev("for(const p of ['pinching','panMode','dragging'])0;activePointers.clear();");
await touch('touchStart',[{x:CX,y:CY,id:63}]);
for(let s=1;s<=4;s++){await touch('touchMove',[{x:CX+20*s,y:CY,id:63}]);await wait(30);}
await touch('touchEnd',[]);await wait(100);
out.T7_pointercancel={state:cancelState,final:await snap()};

// ============ 触控板 / 滚轮通道 ============
// W1 纵向两指滑动 = 平移画面，缩放不变
await ev(RESET);
for(let s=0;s<8;s++){await wheel(0,30,false);await wait(30);}
await wait(120);
out.W1_wheel_v_pan=await snap();

// W2 横向两指滑动 = 平移画面，缩放不变
await ev(RESET);
for(let s=0;s<8;s++){await wheel(30,0,false);await wait(30);}
await wait(120);
out.W2_wheel_h_pan=await snap();

// W3 ctrl+wheel（触控板捏合）= 缩放，页面比例恒 1
await ev(RESET);
for(let s=0;s<8;s++){await wheel(0,-20,true);await wait(30);}
await wait(120);
out.W3_wheel_ctrl_zoom=await snap();

// W4 切到「滚轮=缩放」模式后，普通滚轮应缩放
await ev(RESET+"document.getElementById('wheelMode').click();");
const modeAfter=await ev("wheelMode");
for(let s=0;s<8;s++){await wheel(0,30,false);await wait(30);}
await wait(120);
out.W4_wheel_zoom_mode={mode:modeAfter,s:await snap()};

// W5 切回「滚轮=平移」
await ev("document.getElementById('wheelMode').click();");
out.W5_back_to_pan=await ev("wheelMode");

// ===== W6 鼠标滚轮应缩放（2026-12-15 新增）=====
// 老毛病复发：滚轮默认恒为「平移」，鼠标用户滚轮只能平移、完全无法缩放
//   （触控板需要平移是对的，把鼠标滚轮一并挡掉就等于「放大缩小失灵」）。
//   现在默认「自动」：按滚轮来源分流——鼠标滚轮（deltaY 为 100 的整数倍）→ 缩放，
//   触控板双指滑动（delta 细小）→ 平移。两种设备都必须能用。
await ev(RESET+"try{localStorage.removeItem('cosmos_wheel_mode');}catch(e){}");
await ev("wheelMode='auto';applyWheelMode();");
const mouseWheel=async(dy)=>send('Input.dispatchMouseEvent',{type:'mouseWheel',x:VW/2,y:VH/2,deltaX:0,deltaY:dy,pointerType:'mouse'});
// W6a 鼠标滚轮：deltaY=100（整数倍、像素模式）→ 缩放
await ev(RESET);
for(let s=0;s<6;s++){await mouseWheel(-100);await wait(30);}
await wait(150);
out.W6a_mousewheel_zoom=await snap();
// W6b 触控板双指滑动：deltaY=30（细小）→ 平移，zoom 不变
await ev(RESET);
for(let s=0;s<8;s++){await mouseWheel(30);await wait(30);}
await wait(150);
out.W6b_trackpad_pan=await snap();
// W6c 三态循环：自动 → 缩放 → 平移 → 自动
await ev("wheelMode='auto';applyWheelMode();");
const cyc=[];
for(let s=0;s<4;s++){await ev("document.getElementById('wheelMode').click();");cyc.push(await ev("wheelMode"));}
out.W6c_cycle=cyc;
out.W6c_label=await ev("(document.getElementById('wheelModeVal')||{}).textContent");

// ===== T8 覆盖层上捏合仍应缩放（2026-12-15 新增）=====
// 老毛病复发：捏合只挂在 canvas 上，顶栏 / 视图标签页 / 图例 / 筛选条这些浮层
//   挡住的地方双指完全无响应（死区）→ 用户表现为「双指集中某个区域放大，没反应」。
//   现在捏合挂在 document 捕获阶段，手指落点不再影响能否缩放。
{
  // 桌面视口的工具条在右上角、中央列没有覆盖层 → 探测点必须在「被 UI 覆盖层挡住」
  // 且不在可滚动面板内的位置。先扫中央列，再扫整行。
  const probe=await ev(`(()=>{const OK=e=>e&&e.tagName!=='CANVAS'&&!e.closest('.tl-body,.sc-body,.cardBody,.results');
    for(let y=60;y<300;y+=6){const e=document.elementFromPoint(${VW}/2,y);
      if(OK(e))return JSON.stringify({x:${VW}/2,y:y,hit:e.id||e.className||e.tagName});}
    for(let x=40;x<${VW}-40;x+=8){for(let y=60;y<300;y+=8){const e=document.elementFromPoint(x,y);
      if(OK(e))return JSON.stringify({x:x,y:y,hit:e.id||e.className||e.tagName});}}
    return null;})()`);
  let pt=null; try{ pt=probe?JSON.parse(probe):null; }catch(e){ pt=null; }
  if(pt){
    await ev(RESET);
    await touch('touchStart',[{x:pt.x-18,y:pt.y,id:31},{x:pt.x+18,y:pt.y,id:32}]);
    await wait(60);
    for(let s=1;s<=4;s++){await touch('touchMove',[{x:pt.x-18-30*s,y:pt.y,id:31},{x:pt.x+18+30*s,y:pt.y,id:32}]);await wait(30);}
    await touch('touchEnd',[]);await wait(120);
    out.T8_overlay_pinch={pt:pt,s:await snap()};
  } else {
    out.T8_overlay_pinch={pt:null,s:await snap()};
  }
}

console.log(JSON.stringify(out));
ws.close();
'''


def run():
    # —— 静态护栏：与 build_v2.py 的构建期断言形成双保险 ——
    src = Path(HTML).read_text(encoding='utf-8')
    guards = ['let wheelMode=', 'function applyWheelMode()', 'cosmos_wheel_mode',
              'if(e.ctrlKey||e.metaKey)', 'wheelMode==="pan"', 'id="wheelMode"',
              'id="wheelModeVal"', 'wheelPan', 'wheelZoom',
              'if(pinching||!activePointers.size){ pinching=false; pinchD=0; pinchMid=null; }',
              'if(!pinchD){', 'function multiTouch()', 'const HOLD_MS=420']
    missing = [g for g in guards if g not in src]
    if missing:
        print('FAIL 手势静态护栏缺失:', missing)
        return 1
    print('=== 手势回归测试（CDP 真实触摸 / 真实滚轮）===')
    print('文件:', HTML)
    for g in guards:
        print(f'  护栏 {g:<62} ✓')

    with tempfile.NamedTemporaryFile('w', suffix='.mjs', delete=False, encoding='utf-8') as f:
        f.write(MJS)
        mjs = f.name
    cdp_file = '/tmp/ab_cdp_gesture.txt'
    results = {}
    try:
        for mode in ('mobile', 'desktop'):
            subprocess.run([AB, 'open', _fresh_url()], capture_output=True, check=True)
            _assert_fresh()
            cdp = subprocess.run([AB, 'get', 'cdp-url'], capture_output=True, text=True, check=True).stdout.strip().split('\n')[-1]
            Path(cdp_file).write_text(cdp, encoding='utf-8')
            raw = subprocess.run([NODE, mjs, cdp_file, mode], capture_output=True, text=True, check=True).stdout.strip()
            results[mode] = json.loads(raw)
            subprocess.run([AB, 'close'], capture_output=True)
    finally:
        os.unlink(mjs)
        if os.path.exists(cdp_file):
            os.unlink(cdp_file)

    ok = True
    for mode, d in results.items():
        print('=' * 72)
        print(f'手势回归 · {mode} 视口 {d["vw"]}×{d["vh"]}')
        print('=' * 72)
        t = d

        def check(name, cond, detail):
            nonlocal ok
            print(f'  {name:<34} {"OK" if cond else "FAIL"}   {detail}')
            if not cond:
                ok = False

        s = t['T1_rotate']
        check('T1 单指短拖=旋转', abs(s['yaw'] + 0.38) > .1 and abs(s['panX']) < 1 and abs(s['panY']) < 1,
              f"yaw={s['yaw']} pan=({s['panX']},{s['panY']})")
        s = t['T2_longpress_pan']
        check('T2 单指长按=平移', s['panX'] > 50 and abs(s['yaw'] + 0.38) < 1e-2,
              f"panX={s['panX']} yaw={s['yaw']}")
        s = t['T3_pinch']
        check('T3 双指捏合=缩放', s['zoom'] > 1.7 and abs(s['pageScale'] - 1) < .02,
              f"zoom={s['zoom']} page={s['pageScale']}")
        s = t['T4_twofinger_pan']
        check('T4 双指平移=平移画面', s['panX'] > 40 and abs(s['zoom'] - 1) < .05,
              f"panX={s['panX']} zoom={s['zoom']}")
        s = t['T5_rotate_after_pinch']
        check('T5 捏合后单指仍能旋转', abs(s['yaw'] + 0.38) > .1, f"yaw={s['yaw']}")
        s = t['T6_pinch_selfheal']
        check('T6 漏 touchstart 捏合自愈', s['zoom'] > 1.1, f"zoom={s['zoom']}（修复前恒为 1）")
        s = t['T7_pointercancel']
        st, fin = s['state'], s['final']
        check('T7 pointercancel 状态复位', st['pinching'] is False and st['pinchD'] == 0,
              f"pinching={st['pinching']} pinchD={st['pinchD']}")
        check('T7 cancel 后手势仍可用', abs(fin['yaw'] + 0.38) > .1, f"yaw={fin['yaw']}")
        s = t['W1_wheel_v_pan']
        check('W1 触控板纵向滑动=平移', s['panY'] > 40 and abs(s['zoom'] - 1) < .02,
              f"panY={s['panY']} zoom={s['zoom']}（修复前 zoom 掉到 0.2、panY=0）")
        s = t['W2_wheel_h_pan']
        check('W2 触控板横向滑动=平移', s['panX'] > 40 and abs(s['zoom'] - 1) < .02,
              f"panX={s['panX']} zoom={s['zoom']}（修复前 zoom 涨到 33 倍、panX=0）")
        s = t['W3_wheel_ctrl_zoom']
        check('W3 ctrl+滚轮=缩放', s['zoom'] > 1.2 and abs(s['pageScale'] - 1) < .02,
              f"zoom={s['zoom']} page={s['pageScale']}")
        s = t['W4_wheel_zoom_mode']
        check('W4 滚轮缩放模式生效', s['mode'] == 'zoom' and s['s']['zoom'] < 0.9,
              f"mode={s['mode']} zoom={s['s']['zoom']}")
        check('W5 可切回滚轮平移模式', t['W5_back_to_pan'] == 'pan', f"mode={t['W5_back_to_pan']}")
        # —— 2026-12-15 新增：滚轮来源自动分流 ——
        s = t.get('W6a_mousewheel_zoom')
        check('W6a 鼠标滚轮=缩放（默认自动态）',
              s is not None and s['zoom'] > 1.2 and abs(s['pageScale'] - 1) < .02,
              f"zoom={s['zoom'] if s else None} page={s['pageScale'] if s else None}"
              f"（修复前恒为 1：鼠标滚轮只能平移，放大缩小完全失灵）")
        s = t.get('W6b_trackpad_pan')
        check('W6b 触控板双指滑动=平移（自动态不误伤）',
              s is not None and s['panY'] > 40 and abs(s['zoom'] - 1) < .02,
              f"panY={s['panY'] if s else None} zoom={s['zoom'] if s else None}")
        cyc = t.get('W6c_cycle')
        check('W6c 滚轮三态循环（自动→缩放→平移→自动）',
              cyc == ['zoom', 'pan', 'auto', 'zoom'], f"cycle={cyc}")
        check('W6d 滚轮按钮显示当前态', t.get('W6c_label') in ('自动', 'Auto', '缩放', '平移', 'Zoom', 'Pan'),
              f"label={t.get('W6c_label')}")
        # —— 2026-12-15 新增：覆盖层上捏合不得是死区 ——
        s = t.get('T8_overlay_pinch')
        check('T8 浮层（顶栏等）上双指捏合仍可缩放',
              s is not None and s.get('pt') and s['s']['zoom'] > 1.2
              and abs(s['s']['pageScale'] - 1) < .02,
              f"hit={s['pt']['hit'] if s and s.get('pt') else None} "
              f"zoom={s['s']['zoom'] if s else None}（修复前恒为 1：死区）")

    print()
    print('结果:', 'PASS ✅' if ok else 'FAIL ❌')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(run())
