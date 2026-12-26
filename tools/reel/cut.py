import subprocess
S=1.3
SEG=[(13.08,14.10),(14.18,16.16),(16.50,18.04),(18.56,19.72),(2.50,5.02),(5.20,5.60),(8.88,10.62),(20.50,24.28),(24.90,26.50),(26.70,27.34),(27.62,29.22),(29.70,31.38),(32.12,33.90),(34.10,35.44),(35.60,38.70),(44.70,47.92),(49.36,51.54)]
f='';n=len(SEG)
for i,(a,b) in enumerate(SEG):
    d=b-a
    f+=f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.02}:d=0.02[a{i}];"
f+=''.join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a];[v]setpts=PTS/{S},fps=30[vo];[a]atempo={S}[ao]"
subprocess.check_call(['ffmpeg','-nostdin','-v','error','-y','-i','../r0878/up.mp4','-filter_complex',f,'-map','[vo]','-map','[ao]','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','base.mp4'])
c=0
for a,b in SEG: print('%.3f-%.3f raw %.2f'%(c/S,(c+b-a)/S,a)); c+=b-a
