"""Offline captioned scientific explainer; Pillow and OpenCV, no paid service."""
from pathlib import Path
import json, textwrap
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'outputs'/'iteration_03'
SCRATCH=ROOT.parent/'work'/'iteration_03_video'
FONT=Path('C:/Windows/Fonts/segoeui.ttf')
BOLD=Path('C:/Windows/Fonts/segoeuib.ttf')
W,H=1280,720
BG='#111b2a'; FG='#edf3f9'; MUTED='#b4c5d7'; ACCENT='#75dcc6'; GOLD='#f6cf7b'
slides=[
 ('Repair can erase the past',11,
  ['Three finite-model research iterations',
   'Restoring today\'s state and identifying yesterday\'s fault are different tasks.',
   'Every repair and diagnostic in the comparison is explicit.'],
  'Origin = the initial state. Current state = the state after actions.'),
 ('1  |  An irreversible merge',11,
  ['Two origins + the same retained transcript',
   '                 repair',
   'origin 1   ---------------->   same current state',
   'origin 2   ---------------->   same current state',
   'If their target labels differ, no later permitted action can distinguish them.'],
  'Assumption: the state includes every persistent variable affecting future responses.'),
 ('2  |  Separate answers can conflict',13,
  ['Two fault bits, a and w. Health port: (1-a)(1-w).',
   'Possible origins: 10, 01, 11.',
   'Repair w, then test: learn initial a exactly.',
   'Repair a, then test: learn whether a-only repair would have worked at origin.',
   'Each answer is attainable. Both together are not.'],
  'This is a limited-port, trusted-reset example. No full-state assay is supplied.'),
 ('3  |  Two series ports: no order advantage',13,
  ['Three fault bits: a, b, c. A repair sets its own bit to zero.',
   'P = (1-a)(1-b)          Q = (1-b)(1-c)',
   'All initial output groups are singletons except {010,011,101,110,111}.',
   'Inside that group, the first reset removes one original coordinate.',
   'A suitable fixed order can read all surviving coordinates.'],
  'Exact-label feasibility is equivalent for adaptive and fixed repair orders; costs may differ.'),
 ('Change one port: series + parallel',12,
  ['Keep P = (1-a)(1-b). Change Q to 1-bc.',
   'Both ports depend on two components and overlap at b.',
   'Origin                 011       100       110       111',
   'Label a0*b0             0         0         1         1',
   'Initial Q               0         1         1         0'],
  'Four possible origins, all with positive prior. Label asks whether a and b were both faulty.'),
 ('A paid diagnostic selects the safe order',14,
  ['First buy Q. Initial P is always zero on these four origins.',
   'Q=0: {011,111}    -> repair b -> buy P -> label = 1-P',
   'Q=1: {100,110}    -> repair a -> buy P -> label = 1-P',
   'The two answers now identify the origin.',
   'Repair the remaining faulty components; every branch ends at 000.'],
  'No return to the original specimen; no free pre-repair measurement; no hidden response types.'),
 ('Why every fixed order fails',14,
  ['A before B: origins 011 and 111 stay observationally identical',
   'until A merges them physically. Their labels are different.',
   'B before A: the same happens to origins 100 and 110.',
   'Repair C cannot expose either needed distinction.',
   'Every permutation chooses A before B or B before A.'],
  'Fixed policies may still choose diagnostic times and ports adaptively. That does not repair a merge.'),
 ('A fair exact-cost comparison',12,
  ['Uniform prior; each repair and each port query costs one unit.',
   'Restore only: optimal expected cost 3 for either policy class.',
   'Restore + exact label: adaptive optimum 4; every fixed order infeasible.',
   'Best fixed-order label error, ignoring cost: 1/4.',
   'Adaptive cost 4 = two paid probes + mean initial fault count 2.'],
  'Infeasibility is not a speed-up ratio. All policies share the same actions, information and goal.'),
 ('What has, and has not, been established',14,
  ['Proofs cover all finite action histories under the stated contracts.',
   '21,146 support/label cases corroborate the series-port theorem.',
   'Four origins are necessary for this kind of order separation.',
   'A fresh AI reviewer independently checked proofs and computations.',
   'Priority remains unestablished; AI review is not external peer review.'],
  'Synthetic models, not physical experiments. No consciousness or general architecture advantage claim.')
]

def font(size,bold=False):
    return ImageFont.truetype(str(BOLD if bold else FONT),size)

def frame(i,elapsed):
    title,duration,lines,foot=slides[i]
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    d.text((68,40),'CAUSAL DIAGNOSIS  /  FINAL RESEARCH EXPLAINER',font=font(19,True),fill=ACCENT)
    d.text((68,91),title,font=font(42,True),fill=FG)
    d.line((68,158,1212,158),fill='#34465b',width=2)
    y=191
    for line in lines:
        for part in textwrap.wrap(line,78) or ['']:
            d.text((76,y),part,font=font(28),fill=FG);y+=40
        y+=15
    assert y < 600, (i,y)
    d.rounded_rectangle((62,605,1218,668),radius=12,fill='#1c3043')
    for j,s in enumerate(textwrap.wrap(foot,104)):
        d.text((78,613+j*23),s,font=font(20),fill=GOLD)
    d.text((68,686),f'{i+1:02d} / {len(slides):02d}   |   Silent, captioned video. Full proofs and sources: report.txt',font=font(15),fill=MUTED)
    d.rectangle((0,715,int(W*elapsed/sum(s[1] for s in slides)),719),fill=ACCENT)
    return im

def main():
    OUT.mkdir(parents=True,exist_ok=True);SCRATCH.mkdir(parents=True,exist_ok=True)
    # VP8/WebM was locally tested; no codec installation is needed.
    path=OUT/'repair-order-explainer.webm'
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'VP80'),5,(W,H))
    assert writer.isOpened()
    elapsed=0;frame_count=0;script=[]
    for i,(title,duration,lines,foot) in enumerate(slides):
        im=frame(i,elapsed)
        im.save(SCRATCH/f'slide-{i+1:02d}.png')
        script.append(f'{elapsed:03d}-{elapsed+duration:03d} seconds: {title}\n'+'\n'.join(lines)+'\nCaption: '+foot+'\n')
        for sec in range(duration):
            rgb=np.asarray(frame(i,elapsed+sec))
            bgr=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
            for _ in range(5):writer.write(bgr);frame_count+=1
        elapsed+=duration
    writer.release()
    cap=cv2.VideoCapture(str(path));decoded=0
    while True:
        ok,img=cap.read()
        if not ok:break
        assert img.shape[:2]==(H,W)
        decoded+=1
    cap.release();assert decoded==frame_count
    transcript='REPAIR ORDER EXPLAINER\nSilent captioned video; '+str(elapsed)+' seconds.\n\n'+'\n'.join(script)
    transcript+='\nLIMITS: This is a visual teaching aid, not an additional proof or an experiment. The video omits the general erasure formula, all-horizon normal-form details, positive-prior cost formula, coupling construction, source-access qualifications and artifact hashes; consult report.txt. No claim of consciousness, external peer review, physical validation or general architecture advantage. The video was encoded offline with Pillow/OpenCV, with no external generation or voice service.\n'
    (ROOT/'video-transcript.txt').write_text(transcript,encoding='utf-8')
    (OUT/'video-transcript.txt').write_text(transcript,encoding='utf-8')
    thumb=Image.new('RGB',(960,540),BG)
    for k,idx in enumerate(range(len(slides))):
        img=Image.open(SCRATCH/f'slide-{idx+1:02d}.png').resize((320,180))
        thumb.paste(img,((k%3)*320,(k//3)*180))
    thumb.save(SCRATCH/'contact-sheet.png')
    result={'path':str(path),'seconds':elapsed,'frames_written':frame_count,'frames_decoded':decoded,'dimensions':[W,H],'fps':5,'codec':'VP8/WebM','audio':'none; full captions and transcript','bytes':path.stat().st_size}
    (ROOT/'checks'/'video-check.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
