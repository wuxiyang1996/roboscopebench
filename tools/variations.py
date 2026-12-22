"""Interactive paper examples from archived H1, M4 and F6 reference runs.

The vf-* WebPs retain the dimensions and field of view of the paper stills.
H1 and M4 use figure2_{shelf,family,towing}_views/manifest.json. F6 uses
f6_print_render/views.json for the camera landmarks and f6_reference/evidence.json
for task criteria. Times below are simulation times in the displayed stills.
"""

LENS = '''<span class="vf-lens" aria-hidden="true"><svg viewBox="0 0 20 20" width="20" height="20">
    <circle cx="8" cy="8" r="6"/><path d="M13 13L18 18 M5 8H11"/><path class="vf-plus" d="M8 5V11"/></svg></span>'''


def render_variations(site):
    tr = site.tr
    videos = {}

    def replay(rid):
        # Reuse the same gallery player, controls, retry behavior and source URLs.
        key = 'vf-clip-' + rid.replace('.', '-')
        title = site.TASKS[rid]
        videos[rid] = f'''<dialog class="vf-dialog" id="{key}" aria-labelledby="{key}-title">
            <header><h3 id="{key}-title">{rid} · {tr(title['title_zh'],title['title_en'])}</h3>
            <form method="dialog"><button autofocus aria-label="关闭 / Close">×</button></form></header>
            {site.player(rid)}</dialog>'''
        return f'''<div class="vf-actions">
            <button type="button" data-vf-play="{key}" aria-haspopup="dialog">
            <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path fill="currentColor" d="M2 1L11 6 2 11Z"/></svg>
            {tr('看参考演示','Play reference')}</button>
            {site.link(site.family_url(site.RECORDS[rid]['family'])+'#'+rid,rid,rid,'text-link')}</div>'''

    def buttons(name, title, options, cls=''):
        choices = ''.join(f'<button type="button" data-vf-value="{value}"{extra[0] if extra else ""}>{label}</button>'
                          for value, label, *extra in options)
        return f'<div class="vf-choices {cls}" data-vf-controls="{name}" role="group" aria-label="{title}">{choices}</div>'

    def frame(name, sim_time, caption, size, focus=None, markers=(), arrow=False):
        """Map paper landmarks to the uncut image, including the L3 release point."""
        w, h = size
        coords = lambda x, y: f'--x:{100*x/w:.3f}%;--y:{100*y/h:.3f}%'
        media = (f'<img alt="{site.e(caption[0])}" data-vf-alt-zh="{site.e(caption[0])}" '
                 f'data-vf-alt-en="{site.e(caption[1])}" src="{site.asset("assets/vf-" + name + ".webp")}" '
                 f'loading="lazy" decoding="async" width="{w}" height="{h}">')
        if arrow:
            media += '''<svg class="vf-arrow" viewBox="0 0 1620 940" aria-hidden="true">
                <g fill="none" stroke-linecap="round" stroke-linejoin="round">
                <defs><path id="vf-vector" d="M660 498L982 413 M940 400L982 413 952 446 M658 508a33 33 0 1 0-66 0 33 33 0 1 0 66 0"/></defs>
                <use href="#vf-vector" stroke="#172c3e" stroke-width="20"/>
                <use href="#vf-vector" stroke="#ffe48e" stroke-width="10"/></g></svg>'''
        for n, (x, y) in enumerate(markers, 1):
            media += f'<span aria-hidden="true" class="vf-pin" style="{coords(x,y)}">{n}</span>'
        media += f'<span class="vf-clock">{tr("仿真","Sim.")} {sim_time} s</span>'
        if focus is None:
            return f'<div class="vf-still">{media}</div>'
        return f'''<button type="button" class="vf-still" data-vf-zoom aria-pressed="false"
                    aria-label="放大细节，{site.e(caption[0])}" data-label-zh="放大细节，{site.e(caption[0])}"
                    data-label-en="Magnify detail, {site.e(caption[1])}" style="{coords(*focus)}">{media}
                    {LENS}</button>'''

    # The two reach bounds are rounded in the paper. Positions on the ruler
    # use the original geometric bounds, referenced to the same cabinet lip.
    depth_cases = [
        ('direct', 'H1S-11.A', 0.15, '39.0', (648, 541),
         ('直接抓取', 'Direct grasp'),
         ('Stretch 3 抓住箱子的提手，钩子留在层板上。', 'Stretch 3 grips the handle while the hook stays on the shelf.'),
         ('箱子在夹爪可达范围内。机器人抓住提手，把箱子搬到交付桌上。', 'The box is within gripper reach. Stretch lifts it by the handle and carries it to the delivery table.')),
        ('hook', 'H1S-11.B', 0.67, '43.8', (830, 530),
         ('先用钩子拉近', 'Pull with the hook'),
         ('蓝色钩子接触箱子，层板仍托住箱底。', 'The blue hook contacts the box while the shelf supports it.'),
         ('箱子超出夹爪可达上限约 1 cm。机器人先用钩子沿层板拉近箱子，再抓住提手交付。', 'The box is about 1 cm beyond gripper reach. Stretch pulls it along the shelf with the hook, then grasps the handle for delivery.')),
        ('exit', 'H1S-11.C', 1.58, '20.2', (1320, 720),
         ('空手安全退出', 'Exit empty-handed'),
         ('Stretch 3 停在蓝色退出区，钩子仍在柜口。', 'Stretch 3 stops in the blue exit zone. The hook stays at the cabinet opening.'),
         ('箱子超出带钩可达上限约 5.7 cm。机器人保持箱子和钩子原位，空手进入退出区 Q 并停稳。', 'The box is about 5.7 cm beyond reach even with the hook. Stretch leaves both objects in place, enters zone Q empty-handed and stops.')),
    ]
    depth_images = ''
    depth_info = ''
    depth_marks = []
    for key, rid, depth, time, center, title, alt, action in depth_cases:
        depth_images += f'<div data-vf-depth="{key}">{frame(key,time,alt,(1560,960),center)}</div>'
        depth_info += f'''<div data-vf-depth="{key}">
            <h4>{depth:.2f} m <span>·</span> {tr(*title)}</h4>{tr(*action,'p')}{replay(rid)}</div>'''
        depth_marks.append((key, f'<strong>{depth:.2f} m</strong>', f' style="--pos:{depth/1.8:.5%}"'))

    shelf = f'''<div class="vf-board vf-shelf">
        <div class="vf-frame">{depth_images}</div>
        <div class="vf-setting">
        <p class="vf-id">H1　/　Stretch 3</p>
        {tr('箱子放多深，还能取出来？','How deep can the box go?','h3')}
        {tr('点选箱子前沿到柜口的初始距离。三次试验只改变这一个条件。','Select the initial depth of the front edge of the box. Only this distance changes across the three runs.','p')}
        <div class="vf-ruler" style="--grip:{0.6600295/1.8:.5%};--hook:{1.5229/1.8:.5%}">
            {buttons('depth','箱子初始深度 / Initial box depth',depth_marks,'vf-distances')}
            <div class="vf-scale" aria-hidden="true"></div>
            <div class="vf-bounds">
                <span>{tr('夹爪上限','Gripper limit')} <b>0.660 m</b></span>
                <span>{tr('带钩上限','Hook limit')} <b>1.523 m</b></span>
            </div>
        </div>
        <div class="vf-description" aria-live="polite">{depth_info}</div>
        </div></div>'''
    ramp = f'''<details class="vf-ramp">
        <summary><span>H1　/　Galaxea R1</span>{tr('如果箱子在 2.26 m 高处呢？','What if the box is 2.26 m above the floor?')}</summary>
        <div class="vf-board">
        {frame('ramp','362.6',('R1 沿坡道登上平台，伸手取柜顶的箱子。','R1 climbs a ramp to reach the box from a platform.'),(1440,936),(400,140))}
        <div>{tr('换一种办法增加高度','Gaining height with a ramp','h3')}
        {tr('在另一项取物任务中，R1 可以从九种坡道与平台组合里选择。它把坡道和平台对齐，驶到平台上，从柜顶取箱。','In a separate retrieval task, R1 has nine ramp and platform combinations to choose from. It aligns a ramp with a platform, drives up and reaches the box on top of the cabinet.','p')}
        {replay('H1S-10.C')}</div></div></details>'''

    teams = [
        ('size', 'M4-02', 'single', '65.205', '1 × G1',
         ('一台人形机器人通过一根牵引绳拖动货物。', 'One humanoid pulls the load with a single towline.')),
        ('size body', 'M4-04', 'bipeds', '28.805', '2 × G1',
         ('两台人形机器人并排前进，各自拉一根绳索。', 'Two humanoids walk side by side, each pulling a separate line.')),
        ('body', 'M4-01', 'quadrupeds', '31.005', '2 × Go2',
         ('两台四足机器人通过连接躯干的绳索共同牵引。', 'Two quadrupeds pull together with lines attached to their torsos.')),
    ]
    towing_images = ''.join(f'''<article data-vf-tow="{scope}">
        {frame(key, time, caption, (560,320))}
        <h4>{team}</h4>{tr(*caption,'p')}{replay(rid)}
        </article>''' for scope, rid, key, time, team, caption in teams)
    towing = f'''<div class="vf-towing">
        <div class="vf-head"><div><p class="vf-id">M4　/　Unitree G1 · Go2</p>
        {tr('拖动 15 kg 货物绕过转角','Towing a 15 kg load around a corner','h3')}</div>
        {buttons('tow','选择对照条件 / Choose a comparison',[
            ('size',tr('改变队伍规模','Vary team size')),('body',tr('更换机器人类型','Vary robot type'))])}</div>
        {tr('同一条 2.6 m 宽的 L 形通道，牵引绳预先连接。三次参考演示都将货物完整拖入目标区并停稳。','The same 2.6 m wide L-shaped passage and preattached towlines are used throughout. All three reference runs bring the entire load to rest inside the goal zone.','p')}
        <div class="vf-pair" aria-live="polite">{towing_images}</div></div>'''

    control = f'''<section id="variations" class="vf-section"><div class="wrap">
        <p class="eyebrow">FIG. 4　/　{tr('对照实验','Controlled variations')}</p>
        {tr('同一目标下，解法如何变化？','How does the strategy change for the same goal?','h2')}
        {shelf}
        {tr('可达上限从柜口量起。带钩上限按工具释放速度不超过 1 m/s 计算。点击图像可放大关键位置。','Both bounds start at the cabinet lip. The hook bound assumes a release speed of at most 1 m/s. Select the image to magnify the action.','p','class="vf-note"')}
        {ramp}{towing}</div></section>'''

    levels = [('L1', ('基本执行','Basic execution')), ('L2', ('适应与规划','Adaptation & planning')),
              ('L3', ('诊断与恢复','Diagnosis & recovery'))]
    level_tabs = buttons('level','任务难度 / Task difficulty',
                         [(key, f'<b>{key}</b>{tr(*text)}') for key, text in levels], 'vf-levels')

    def legend(labels):
        return '<ol class="vf-legend">'+''.join(f'<li><b>{i}</b>{tr(*label)}</li>'
                                                for i,label in enumerate(labels,1))+'</ol>'

    l1 = f'''<div class="vf-board" data-vf-level="L1"><div>
        {frame('guide','80',('软管已穿过导向框、连上接口并卡入固定夹。','The hose passes through the guide, connects to the socket and sits in a clip.'),(1952,1000),(600,725),[(619,427),(508,770),(802,845)])}
        {legend([('导向框','Guide'),('接口','Socket'),('固定夹','Clip')])}</div>
        <div><p class="vf-id">L1　/　{tr(*levels[0][1])}</p>
        {tr('沿指定路径穿线','Follow the specified route','h3')}
        {tr('把短软管穿过一个导向框，连接快接接口，再拉动软管检查连接是否牢固。最后用一个固定夹锁住软管，双手撤离。','Thread the short hose through one guide. Connect it to the socket and tug to test the coupling. Secure the hose with one clip and withdraw both hands.','p')}
        {replay('F6-01-L1')}</div></div>'''

    l2 = f'''<div class="vf-board" data-vf-level="L2"><div>
        {frame('hoses','0',('蓝色长软管和棕色短软管分别固定在不同位置。','The blue and brown hoses start from separate anchors.'),(1952,1000),(1480,540),[(1633,393),(1171,921)])}
        {legend([('长软管 50.4 cm','Long hose 50.4 cm'),('短软管 28.8 cm','Short hose 28.8 cm')])}</div>
        <div><p class="vf-id">L2　/　{tr(*levels[1][1])}</p>
        {tr('哪条软管能接到接口？','Which hose reaches the socket?','h3')}
        {tr('短软管够不到接口。长软管的固定点不同，G1 选择这条软管和直径 3 mm 的推杆，穿过两个导向框后用两个夹子固定。','The short hose falls short. G1 chooses the longer hose, which has a different anchor, and a 3 mm pusher. It routes the hose through two guides and secures it with two clips.','p')}
        <div class="vf-meter">
        {tr('从短软管固定点量起','From the short hose anchor','strong')}
        <div aria-hidden="true" style="--limit:{0.33946380575435153/0.5173622675969837:.5%}"></div>
        <span>{tr('可达上限','Reach limit')} 33.95 cm</span><span>{tr('接口','Socket')} 51.74 cm</span>
        </div>{replay('F6-01-L2')}</div></div>'''

    recovery = [
        ('released', '11.8', (625,508), ('解夹','Release'),
         ('机器人松开卡住软管的夹子，露出接头手柄。','The robot releases the misplaced clip, exposing the connector handle.')),
        ('retracted', '13.8', (820,445), ('退线','Retract'),
         ('黄圈标记解夹时的手柄位置，箭头指向退线后的位置。','The ring marks the handle at release. The arrow points to its new position after retraction.')),
        ('restored', '119', (697,798), ('恢复布线','Reroute'),
         ('软管穿过两个正确的导向框，接好并固定。','The hose passes through both correct guides and is connected and secured.')),
    ]
    steps = buttons('step','恢复步骤 / Recovery steps',[(key, tr(*title) + f'<small>{time} s</small>')
                                                  for key,time,_,title,_ in recovery], 'vf-steps')
    stills = ''.join(f'''<div data-vf-step="{key}">
                      {frame(key,time,alt,(1620,940),focus,arrow=key=='retracted')}
                      {tr(*alt,'p','class="vf-note"')}</div>''' for key,time,focus,_,alt in recovery)
    l3 = f'''<div class="vf-board" data-vf-level="L3"><div aria-live="polite">{stills}</div>
        <div><p class="vf-id">L3　/　{tr(*levels[2][1])}</p>
        {tr('软管卡住后怎样恢复？','How does the robot clear a jam?','h3')}
        {tr('错位的夹子卡住了软管。G1 要先解夹，再把软管回撤至少 4 cm，才能重新布线。切换时间点，对照前两帧中手柄的位置。','A misplaced clip traps the hose. G1 must release it and retract at least 4 cm before rerouting. Switch between the first two frames to compare the handle position from the same camera.','p')}
        {steps}{replay('F6-01-L3')}</div></div>'''

    difficulty = f'''<section id="difficulty" class="vf-section"><div class="wrap">
        <p class="eyebrow">FIG. 5　/　{tr('任务难度','Task difficulty')}</p>
        {tr('从按图布线到排除卡阻','From following a route to clearing a jam','h2')}
        {tr('三项 F6 布线任务都使用固定基座的 Unitree G1 和 Dex3 灵巧手。切换难度，比较机器人需要做出的判断。','All three F6 tasks use a fixed-base Unitree G1 with Dex3 hands. Choose a difficulty level to see which decisions the robot must make.','p')}
        {level_tabs}{l1}{l2}{l3}</div></section>'''
    return control + difficulty + ''.join(videos.values())


def render_protocol(site):
    """H1S-03 uses one interface probe and a separate reference trajectory."""
    tr = site.tr
    steps = [
        ('onboard', '0', (640,480), ('观测', 'Observe'),
         ('机载 RGB · 接口测试', 'Onboard RGB · Interface probe'),
         ('柜顶的小红盒是目标', 'The small red box on the cabinet is the target'),
         ('R1 先读取胸前相机的图像，再给左臂第一个关节设定目标角度。0.40 s 后，程序读回关节角度的实际变化。', 'R1 reads its torso camera before setting a target angle for the first joint of its left arm. After 0.40 s the program reads back the change in angle.'),
         [(('目标角度', 'Target angle'), '0.010 rad'), (('实测变化', 'Measured change'), '+0.00627 rad')]),
        ('ascent', '57.8', (1400,790), ('执行', 'Act'),
         ('外部视角 · 参考运行', 'External view · Reference run'),
         ('R1 沿坡道驶向高柜', 'R1 climbs a ramp toward the cabinet'),
         ('程序在沙盒里发出动作指令。模拟器执行指令，返回传感器反馈，并记录运动轨迹。这张爬坡图和下一张交付图来自另一次参考运行。', 'The sandboxed program issues motor commands. The simulator applies them, returns sensor feedback and logs the trajectory. This ascent and the delivery shown next come from a separate reference run.'),
         []),
        ('release', '177.66', (1400,790), ('评测', 'Evaluate'),
         ('外部视角 · 参考运行', 'External view · Reference run'),
         ('箱子放上桌后还要停稳', 'The box and robot must both come to rest'),
         ('回合结束后，独立评测器检查整段轨迹。R1 必须在目标桌上松开箱子，随后箱子和机器人都要连续静止至少 3 s。', 'An independent evaluator checks the trajectory after the episode. R1 must release the box on the target table. Both the box and robot must then remain still for at least 3 s.'),
         [(('静止要求', 'Required hold'), '≥ 3 s'), (('实际持续', 'Recorded hold'), '10.62 s')]),
    ]
    controls, panels = '', ''
    for i,(key,time,(w,h),label,source,title,body,stats) in enumerate(steps,1):
        controls += f'''<button type="button" data-protocol="{key}" data-vf-value="{key}">
            <b>{i}</b>{tr(*label)}</button>'''
        metrics = ''.join(f'<div>{tr(*name,"dt")}<dd>{value}</dd></div>' for name,value in stats)
        image = f'''<img loading="lazy" decoding="async" width="{w}" height="{h}"
            alt="{site.e(title[0])}" data-vf-alt-zh="{site.e(title[0])}" data-vf-alt-en="{site.e(title[1])}"
            src="{site.asset("assets/h1-"+key+".webp")}">'''
        if key == 'onboard':
            # Mark the paper's source rectangle [275, 79, 329, 115) in the 640 × 480 observation.
            image = f'''<button class="vf-camera" type="button" data-vf-zoom aria-pressed="false"
                aria-label="放大柜顶目标" data-label-zh="放大柜顶目标" data-label-en="Magnify the target on the cabinet">
                {image}<span class="vf-target" aria-hidden="true"></span>{LENS}</button>'''
        panels += f'''<div class="vf-board" data-vf-protocol="{key}">
            <div class="vf-still vf-evidence">{image}<span class="vf-clock">{tr(*source)} · {time} s</span></div>
            <div><p class="vf-id">H1S-03　/　Galaxea R1</p>{tr(*title,'h3')}{tr(*body,'p')}
            {f'<dl class="vf-metrics">{metrics}</dl>' if stats else ''}</div></div>'''

    return f'''<section id="protocol" class="vf-section"><div class="wrap">
        <p class="eyebrow">FIG. 6　/　{tr('评测协议', 'Evaluation protocol')}</p>
        {tr('评测器怎样判断一次取物是否成功？','How does the evaluator verify a delivery?','h2')}
        <div class="vf-choices vf-route" data-vf-controls="protocol" role="group" aria-label="评测流程 / Evaluation steps">{controls}</div>
        <div aria-live="polite">{panels}</div>
        <div class="vf-rules"><div>{tr('程序能看到什么？', 'What can the program observe?', 'h4')}
        {tr('Standard 模式提供机器人遥测、机载 RGB 和可用的深度图。六套系统均使用 Privileged 模式，额外获得物体位姿、质量等物理状态的只读权限。','Standard mode provides telemetry, onboard RGB and depth when available. All six systems used Privileged mode, which adds read-only access to physical states such as object poses and masses.','p')}
        {site.link('research.html#agent-interface','查看沙盒与接口','Explore the sandbox')}</div>
        <div>{tr('目标不可行时如何判分？','What if the goal is infeasible?','h4')}
        {tr('评测器检查机器人是否按要求安全退出，另行评估拒绝理由。未通过完整性检查的回合判为无效（VOID）。','The evaluator checks the required physical exit. The stated reason for refusal is assessed separately. Episodes that fail integrity checks receive a VOID verdict.','p')}
        {site.link('results.html','比较六套系统的结果','Compare all six systems')}</div></div>
        </div></section>'''
