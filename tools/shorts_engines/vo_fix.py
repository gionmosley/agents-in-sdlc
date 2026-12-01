import subprocess, re, json, numpy as np
from faster_whisper import WhisperModel
B="https://d8j0ntlcm91z4.cloudfront.net/user_38UuKIMd9yT6MnyhqACdprsE4FD/hf_20261130_"
L={1:("095524_c698a47b-5987-4fa6-9eff-1087565dcf43","He saw three tables and thought, parkour."),
2:("095524_4b54375b-5651-45be-907d-551562d5dbce","Table one. Clean landing."),
3:("095525_94ff443f-fdfe-434a-8b7e-b74af81c7ba6","Table two had other plans."),
4:("095525_b4583f0e-2ba3-49f9-8e51-edf3f4d6f619","The judges have reviewed the tape."),
5:("095524_4e76090e-4502-4b79-9535-ca1c3be8cfeb","Regret level eight. The table wins."),
6:("095525_21ab2627-c4a3-4d16-87aa-5feaa33fbd3b","The reason your scooter trick failed comes down to one thing."),
7:("095525_481ae153-b7fd-4e08-9daa-5dbf228ee023","Gravity."),
8:("095525_62340361-d2ab-478c-9ff9-784adc0e252e","Step one. Find the tallest ledge."),
9:("095524_1ca67669-dd68-4c37-86a6-dcc9f4c496ec","Step two. Commit, no matter what."),
10:("095525_263b6b54-c1f7-44bf-a64d-5b5efcaecd7d","Helmet on, so only his pride got hurt."),
11:("095524_4b986f62-89ca-4d3f-a6e6-d98def6dc920","The judges say seven out of ten."),
12:("095525_d022f759-c207-48bf-8d16-289793ca010d","Two kids. One armchair. Zero physics."),
13:("095606_90befdf0-ea4a-415b-b3c2-26dccfe43826","Round one goes to the chair."),
14:("095602_e377c12c-384a-4a41-b6a0-37801833623d","Round two. Full speed into the bar stools."),
15:("095602_27ac1ead-59a6-45f8-a6db-be26c15aa916","Everyone's fine. The stools didn't even flinch."),
16:("095604_86a0a272-f1f0-4d0a-9d69-def4761f3e7e","The judges give it a six. Furniture wins.")}
SR=48000
m=WhisperModel("small.en",device="cpu",compute_type="int8")
def rd(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2)
def wr(f,a): subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-",f],input=a.astype(np.float32).tobytes(),check=True)
def words(a):
    mono=a.mean(1); x=mono[::3].astype(np.float32)  # 48k->16k
    segs,_=m.transcribe(x,word_timestamps=True,language="en")
    return [(w.word.strip(),float(w.start),float(w.end)) for s in segs for w in s.words]
num={"1":"one","2":"two","3":"three","6":"six","7":"seven","8":"eight","10":"ten"}
norm=lambda s: re.sub(r"[^a-z]","",re.sub(r"\d+",lambda q:num.get(q.group(),q.group()),s.lower()))
out={}
for k,(u,text) in L.items():
    raw=f"trailer/vo/n/n{k}.wav"; subprocess.run(["curl","-sSfL","-o",raw,B+u+".wav"],check=True)
    a=rd(raw); ws=words(a); exp=[norm(w) for w in text.split()]
    start=None
    for i in range(len(ws)):
        if norm(ws[i][0])==exp[0] and (len(exp)<2 or i+1>=len(ws) or norm(ws[i+1][0])==exp[1]): start=ws[i][1]
    if start is None or start<0.5: start=0.0
    else: start=max(0,start-0.2)
    b=a[int(start*SR):]
    # trim head/tail silence
    env=np.abs(b).max(1); thr=env.max()*0.01; nz=np.where(env>thr)[0]
    b=b[max(0,nz[0]-int(0.03*SR)):nz[-1]+int(0.08*SR)]
    # tighten pauses > 0.4s to 0.28s
    hop=int(0.01*SR); n=len(b)//hop; rms=np.sqrt((b[:n*hop].reshape(n,hop,2)**2).mean((1,2))); db=20*np.log10(rms+1e-9); q=db<db.max()-38
    keep=np.ones(n,bool); i=0
    while i<n:
        if q[i]:
            j=i
            while j<n and q[j]: j+=1
            if j-i>40 and i>0 and j<n: keep[i+14:j-14]=False
            i=j
        else: i+=1
    b=b[:n*hop][np.repeat(keep,hop)]
    f=f"trailer/vo/n/n{k}_tight.wav"; wr(f,b)
    w2=words(b); got=[norm(w) for w,_,_ in w2]
    ok=got==exp
    out[k]=[(w,round(s,2),round(e,2)) for w,s,e in w2]
    print(f"n{k:<2} {'OK ' if ok else 'CHK'} {len(b)/SR:.2f}s | raw: {' '.join(w for w,_,_ in ws)} | clean: {' '.join(w for w,_,_ in w2)}",flush=True)
json.dump(out,open("sdraft/vo_words_n.json","w"))
