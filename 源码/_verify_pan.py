# -*- coding: utf-8 -*-
"""平移回归测试：用 CDP 真实触摸事件（非合成 TouchEvent），验证：
  1) 单指长按 >=420ms 进入平移模式，四方向跟手平移，yaw/pitch 不变
  2) 短按拖动仍然旋转（不被长按逻辑误伤）
  3) 双指捏合仍然缩放，且页面比例恒 1
  4) 方向控制盘点击能平移（宿主接管手势时的兜底）

合成 TouchEvent 不触发真实 pointer 事件链，掩盖过真机 bug，本脚本必须走 CDP。

用法：python3 _verify_pan.py [html路径]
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
await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true});
await new Promise(r=>setTimeout(r,300));
await ev("document.getElementById('veil').style.display='none'");
const RESET="panX=0;panY=0;tPanX=0;tPanY=0;yaw=-0.38;pitch=-1.12;tYaw=-0.38;tPitch=-1.12;zoom=1;tZoom=1;";
const SNAP='JSON.stringify({panX:+panX.toFixed(1),panY:+panY.toFixed(1),yaw:+yaw.toFixed(4),pitch:+pitch.toFixed(4),zoom:+zoom.toFixed(2),panMode:panMode,pageScale:window.visualViewport?.scale||1})';
const touch=(type,pts)=>send('Input.dispatchTouchEvent',{type,touchPoints:pts});

// ---- 1) 长按平移四方向：按住 520ms 触发 panMode，再跟手移动 ----
const panDirs=[['right',80,0],['left',-80,0],['down',0,70],['up',0,-70]];
const pan=[];
for(const [name,dx,dy] of panDirs){
  await ev(RESET);
  await touch('touchStart',[{x:180,y:400,id:1}]);
  await new Promise(r=>setTimeout(r,520));           // 超过 HOLD_MS
  for(let s=1;s<=4;s++){
    await touch('touchMove',[{x:180+dx*s/4,y:400+dy*s/4,id:1}]);
    await new Promise(r=>setTimeout(r,35));
  }
  const got=JSON.parse(await ev(SNAP));
  await touch('touchEnd',[]);
  await new Promise(r=>setTimeout(r,60));
  pan.push({dir:name,expect:{dx,dy},got});
}

// ---- 2) 短按拖动仍旋转 ----
await ev(RESET);
await touch('touchStart',[{x:180,y:400,id:2}]);
for(let s=1;s<=4;s++){
  await touch('touchMove',[{x:180+15*s,y:400+5*s,id:2}]);
  await new Promise(r=>setTimeout(r,35));
}
await touch('touchEnd',[]);
await new Promise(r=>setTimeout(r,120));
const rotate=JSON.parse(await ev(SNAP));

// ---- 3) 双指捏合仍缩放（距离 100→200，期望 zoom≈2）----
await ev(RESET);
await touch('touchStart',[{x:130,y:400,id:31},{x:230,y:400,id:32}]);
await new Promise(r=>setTimeout(r,50));
for(let s=1;s<=4;s++){
  await touch('touchMove',[{x:130-25*s,y:400,id:31},{x:230+25*s,y:400,id:32}]);
  await new Promise(r=>setTimeout(r,35));
}
await touch('touchEnd',[]);
const pinch=JSON.parse(await ev(SNAP));

// ---- 4) 方向控制盘点击平移 ----
await ev(RESET+"document.getElementById('pad').classList.add('on');");
await ev("document.querySelector('[data-pad=\"r\"]').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true,pointerId:9,pointerType:'mouse'}));document.querySelector('[data-pad=\"r\"]').dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerId:9,pointerType:'mouse'}));");
const padBtn=JSON.parse(await ev(SNAP));

console.log(JSON.stringify({pan,rotate,pinch,padBtn}));
ws.close();
'''


def run():
    src = Path(HTML).read_text(encoding='utf-8')
    guards = ['const activePointers=new Set()', 'let pinching=false',
              'function multiTouch()', 'const HOLD_MS=420',
              'function enterPanMode()', 'function exitPanMode()',
              'holdTimer=setTimeout', 'if(panMode){',
              'id="pad"', 'data-pad="u"', 'data-pad="d"',
              'panX+=dx;panY+=dy;tPanX+=dx;tPanY+=dy;']
    missing = [g for g in guards if g not in src]
    if missing:
        print('FAIL 平移护栏缺失:', missing)
        return 1

    with tempfile.NamedTemporaryFile('w', suffix='.mjs', delete=False, encoding='utf-8') as f:
        f.write(MJS)
        mjs = f.name
    cdp_file = '/tmp/ab_cdp_pan.txt'
    try:
        subprocess.run([AB, 'open', _fresh_url()], capture_output=True, check=True)
        _assert_fresh()
        cdp = subprocess.run([AB, 'get', 'cdp-url'], capture_output=True, text=True, check=True).stdout.strip().split('\n')[-1]
        Path(cdp_file).write_text(cdp, encoding='utf-8')
        raw = subprocess.run([NODE, mjs, cdp_file], capture_output=True, text=True, check=True).stdout.strip()
    finally:
        subprocess.run([AB, 'close'], capture_output=True)
        os.unlink(mjs)
        if os.path.exists(cdp_file):
            os.unlink(cdp_file)

    data = json.loads(raw)
    ok = True
    print('=== 平移回归测试（CDP 真实触摸）===')
    print('文件:', HTML)
    for g in guards:
        print(f'  护栏 {g:<46} ✓')
    print('--- 单指长按四方向平移 ---')
    for r in data['pan']:
        got = r['got']
        dx_ok = abs(got['panX'] - r['expect']['dx']) <= 5
        dy_ok = abs(got['panY'] - r['expect']['dy']) <= 5
        rot_free = abs(got['yaw'] + 0.38) < 1e-3 and abs(got['pitch'] + 1.12) < 1e-3
        pg_ok = abs(got['pageScale'] - 1) < .02
        status = 'OK' if (dx_ok and dy_ok and rot_free and pg_ok) else 'FAIL'
        print(f"  {r['dir']:<6} pan=({got['panX']:>6},{got['panY']:>6}) panMode={got['panMode']} "
              f"yaw={got['yaw']} pitch={got['pitch']} page={got['pageScale']} → {status}")
        if status == 'FAIL':
            ok = False
            if not (dx_ok and dy_ok): print('    ✗ 平移量不符')
            if not rot_free: print('    ✗ 被误判为旋转')
            if not pg_ok: print('    ✗ 整页被放大')

    rot = data['rotate']
    rot_ok = abs(rot['yaw'] + 0.38) > .1 and abs(rot['panX']) < 1 and abs(rot['panY']) < 1
    print(f"--- 短按旋转 --- yaw={rot['yaw']} pitch={rot['pitch']} pan=({rot['panX']},{rot['panY']}) → {'OK' if rot_ok else 'FAIL'}")
    if not rot_ok: ok = False

    pin = data['pinch']
    pinch_ok = pin['zoom'] > 1.7 and abs(pin['pageScale'] - 1) < .02
    print(f"--- 双指缩放 --- zoom={pin['zoom']} page={pin['pageScale']} → {'OK' if pinch_ok else 'FAIL'}")
    if not pinch_ok: ok = False

    pad = data['padBtn']
    pad_ok = pad['panX'] >= 60 and abs(pad['panY']) < 1
    print(f"--- 方向键兜底 --- pan=({pad['panX']},{pad['panY']}) → {'OK' if pad_ok else 'FAIL'}")
    if not pad_ok: ok = False

    print('结果:', 'PASS ✅' if ok else 'FAIL ❌')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(run())
