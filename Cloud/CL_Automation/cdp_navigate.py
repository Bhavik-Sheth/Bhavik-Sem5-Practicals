import asyncio, websockets, json, sys

WS_URI = 'ws://127.0.0.1:9222/devtools/browser/833c56a7-03b8-4d9d-87f3-ac381f739c9a'

async def send_cmd(ws, method, params=None, msg_id=1):
    req = {'id': msg_id, 'method': method}
    if params:
        req['params'] = params
    await ws.send(json.dumps(req))
    while True:
        resp = json.loads(await ws.recv())
        if resp.get('id') == msg_id:
            return resp

async def main():
    async with websockets.connect(WS_URI) as ws:
        # Get targets
        res = await send_cmd(ws, 'Target.getTargets', msg_id=1)
        targets = res['result']['targetInfos']
        page_target = None
        for t in targets:
            if 'instructure.com' in t.get('url', ''):
                page_target = t
                break
        
        target_id = page_target['targetId'] if page_target else None
        
        # If no page target, create one
        target_url = "https://awsacademy.instructure.com/courses/179118/assignments/2160366/submissions/5643829"
        if not target_id:
            res = await send_cmd(ws, 'Target.createTarget', {'url': target_url}, msg_id=2)
            target_id = res['result']['targetId']
        else:
            # Attach and navigate
            pass
            
        print(f"Target ID: {target_id}")
        
        # Attach to target
        attach_res = await send_cmd(ws, 'Target.attachToTarget', {'targetId': target_id, 'flatten': True}, msg_id=3)
        session_id = attach_res['result']['sessionId']
        print(f"Session ID: {session_id}")
        
        # Navigate to assignment
        async def send_session(method, params=None, msg_id=10):
            req = {'id': msg_id, 'method': method, 'sessionId': session_id}
            if params:
                req['params'] = params
            await ws.send(json.dumps(req))
            while True:
                resp = json.loads(await ws.recv())
                if resp.get('id') == msg_id:
                    return resp

        # Navigate
        print("Navigating to assignment...")
        await send_session('Page.enable', msg_id=10)
        nav_res = await send_session('Page.navigate', {'url': target_url}, msg_id=11)
        print("Navigated:", nav_res)
        
        # Wait a bit for load
        await asyncio.sleep(5)
        
        # Evaluate title
        title_res = await send_session('Runtime.evaluate', {'expression': 'document.title'}, msg_id=12)
        print("Page title:", title_res.get('result', {}).get('result', {}).get('value'))

asyncio.run(main())
