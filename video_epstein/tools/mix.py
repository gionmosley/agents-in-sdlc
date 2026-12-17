#!/usr/bin/env python3
"""Mix narration + host dialogue + score into audio/mix.wav, placed per timeline.json."""
import json, subprocess, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
T = json.load(open('timeline.json'))
total = T['total']
ins, parts, labels = [], [], []
for s in T['segs']:
    if s['kind'] == 'narr':
        src, a, b = f"audio/narr/tight/{s['id']}.wav", None, None
    elif s['kind'] == 'host':
        src, a, b = f"host/vc/{s['id']}_vc.wav", s['src_in'], s['src_out']
    else:
        continue
    i = len(ins) // 2
    ins += ['-i', src]
    f = f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo'
    if a is not None:
        f += f',atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.06:.3f}:d=0.06'
    f += f',adelay={int(s["t0"]*1000)}|{int(s["t0"]*1000)}[v{i}]'
    parts.append(f); labels.append(f'[v{i}]')
m = len(ins) // 2
ins += ['-i', 'audio/music/score.mp3']
end = T['segs'][-1]['t0']
fc = ';'.join(parts)
fc += f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0:dropout_transition=0,apad=whole_dur={total}[vox]"
fc += ';[vox]asplit=2[vo][sc]'
# music: bed level, lift on end card, fade out
fc += (f';[{m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},asetpts=PTS-STARTPTS,'
       f"volume='if(gte(t,{end}),0.55,0.27)':eval=frame,afade=t=in:d=1.2,afade=t=out:st={total-2.5}:d=2.5[mu]")
fc += ';[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[duck]'
fc += ';[vo][duck]amix=inputs=2:normalize=0,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.2:LRA=9[out]'
cmd = ['ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', fc, '-map', '[out]',
       '-ar', '48000', '-t', f'{total}', 'audio/mix.wav']
subprocess.run(cmd, check=True)
print('ok audio/mix.wav')
